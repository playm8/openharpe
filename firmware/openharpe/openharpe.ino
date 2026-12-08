// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
/*****************************************************************************
 *  OpenHarpe — contrôleur libre de harpe électrique anti-frelons
 *  Firmware v1.1 (décembre 2026) — un projet Bee Pollen · https://beepollen.fr
 *  Carte : OpenHarpe v1.0 ou v1.1 (PCB JLCPCB, tout traversant)
 *  MCU   : ATtiny85 @ 8 MHz oscillateur interne, BOD 2,7 V
 *
 *  Synthèse de toutes les versions 2024-2025 (ESP32, DHT22, salves, opto,
 *  version continue LDR + pluie du 26/06/2025) + corrections de sûreté :
 *    - booster COUPÉ par défaut (pull-down matériel + logique active HAUT) ;
 *    - commande booster sur PB4 (hors broches ISP => plus de crépitement
 *      pendant la programmation) ;
 *    - capteurs alimentés seulement pendant la mesure (PB2) => fin de
 *      l'électrolyse/corrosion de la plaque pluie ;
 *    - anti-rebond jour/nuit, hystérésis pluie, temps de séchage après pluie ;
 *    - watchdog en mode interruption + reset : réveil 1 s ET reset si blocage ;
 *    - sommeil profond entre deux ticks (consommation MCU ~ quelques µA) ;
 *    - mode continu (par défaut, = ton code du 26/06/25) ou mode salves ;
 *    - repos thermique du booster (50 min de marche / 10 min de repos) ;
 *  Nouveautés v1.1 (revue de sûreté) :
 *    - diagnostic capteurs : LDR bloqué sur « jour » plus de 18 h => DÉFAUT
 *      (booster coupé jusqu'à la prochaine vraie nuit), plaque pluie en
 *      court-circuit signalée ;
 *    - température du boîtier par le capteur INTERNE de l'ATtiny (ADC4, aucune
 *      broche nécessaire) : FROID sous 5 °C, CHAUD au-dessus de 65 °C.
 *
 *  Code 100 % registres + avr-libc : compile avec ATTinyCore (Arduino IDE)
 *  ou avr-gcc seul. Aucune bibliothèque externe.
 *
 *  ── Brochage (DIP-8) ───────────────────────────────────────────────────
 *   pin 1  PB5  RESET   ← ISP (pull-up 10 k)
 *   pin 2  PB3  ADC3    ← RAIN_AO  sortie analogique module pluie (1k+100nF)
 *   pin 3  PB4  sortie  → BOOST_EN grille MOSFET (100 Ω, pull-down 100 k)
 *                          HAUT = booster en marche
 *   pin 4  GND
 *   pin 5  PB0  entrée  ← LDR_DO   sortie logique module LDR (1k série) [MOSI]
 *   pin 6  PB1  sortie  → DEBUG_TX série 9600 8N1 (1k série)          [MISO]
 *   pin 7  PB2  sortie  → SENS_PWR alimentation des 2 modules capteurs [SCK]
 *   pin 8  VCC  (≈ 3,6 V après diode d'isolation + 100 µF)
 *
 *  ── Fusibles (une seule fois, via « Graver la séquence d'initialisation »
 *     dans l'IDE avec ATTinyCore : 8 MHz internal, BOD 2.7V, millis ON) ───
 *     avrdude -c usbasp -p t85 -U lfuse:w:0xE2:m -U hfuse:w:0xDD:m -U efuse:w:0xFF:m
 *****************************************************************************/

#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include <avr/wdt.h>
#include <avr/power.h>
#include <util/delay.h>
#include <stdint.h>

/* =======================  CONFIGURATION UTILISATEUR  ====================== */

// --- Capteur de lumière (module LM393 + LDR, sortie DO) -------------------
#define LDR_DAY_IS_LOW        1     // 1 : DO = LOW quand il fait jour (ton module)

// --- Capteur de pluie (module LM393, sortie AO, plus bas = plus mouillé) --
#define RAIN_WET_BELOW        500   // < 500 => passe en PLUIE   (mouillé ≈ 360)
#define RAIN_DRY_HYST         120   // remonte de +120 au-dessus du mini => SEC
#define RAIN_ENABLED          1     // 0 : ignore la pluie (tests en atelier)

// --- Rythme des mesures et anti-rebond -------------------------------------
#define SAMPLE_PERIOD_S       5     // mesure capteurs toutes les 5 s
#define SENSOR_WARMUP_MS      80    // temps d'établissement des modules
#define DAY_CONFIRM_S         30    // jour confirmé après 30 s de jour continu
#define NIGHT_CONFIRM_S       120   // nuit confirmée après 2 min de nuit continue
#define DRYING_DELAY_S        600   // après la pluie : 10 min de séchage harpe

// --- Mode de fonctionnement du booster --------------------------------------
#define BOOST_MODE_PULSED     0     // 0 : continu (validé 26/06/25) — 1 : salves
#define PULSE_ON_MS           10    // salves : durée ON
#define PULSE_OFF_MS          490   // salves : durée OFF

// --- Repos du booster (protection thermique), 0 = désactivé -------------------
#define RUN_MAX_MIN           50    // après 50 min de marche continue...
#define REST_MIN              10    // ...10 min de repos (0 / 0 = désactivé)

// --- Température du boîtier (capteur interne ATtiny85, ADC4) -----------------
#define TEMP_ENABLED          1     // 0 : ignore la température
#define TEMP_OFFSET_C         0     // étalonnage : (vraie T°) - (T° affichée)
#define TEMP_MIN_C            5     // en dessous : FROID (givre, frelons inactifs)
#define TEMP_MAX_C            65    // au-dessus : CHAUD (booster au repos)

// --- Diagnostic capteurs ------------------------------------------------------
#define LDR_MAX_DAY_H         18    // « jour » continu plus long => LDR en défaut
#define RAIN_SHORT_BELOW      15    // ADC pluie < 15 => plaque/câble en court-circuit

// --- Debug série (adaptateur USB-TTL : RX sur DEBUG_TX, GND commun) ----------
#define DEBUG_ENABLED         1
#define DEBUG_BAUD            9600

/* ==========================  BROCHAGE (ne pas modifier)  =================== */
#define PIN_LDR      PB0
#define PIN_TX       PB1
#define PIN_SENS_PWR PB2
#define PIN_RAIN     PB3      // ADC3
#define PIN_BOOST    PB4
#define RAIN_ADC_MUX 3

/* =====================  Watchdog : désarmement au démarrage  ================
 * Après un reset watchdog, le WDT reste actif (15 ms) : on le coupe avant
 * même l'init du runtime pour éviter une boucle de resets.                   */
uint8_t g_resetCause __attribute__((section(".noinit")));
void wdt_first(void) __attribute__((naked, used, section(".init3")));
void wdt_first(void) {
  g_resetCause = MCUSR;
  MCUSR = 0;
  wdt_disable();
}

/* ===============================  Sortie booster  =========================== */
static inline void boosterSet(uint8_t on) {
  if (on) PORTB |=  _BV(PIN_BOOST);
  else    PORTB &= ~_BV(PIN_BOOST);
}

/* ===============================  Debug série TX  =========================== */
#if DEBUG_ENABLED
#define BIT_US (1000000UL / DEBUG_BAUD)
static void txByte(uint8_t c) {
  uint8_t sreg = SREG;
  cli();
  PORTB &= ~_BV(PIN_TX); _delay_us(BIT_US);            // start
  for (uint8_t i = 0; i < 8; i++) {
    if (c & 1) PORTB |= _BV(PIN_TX); else PORTB &= ~_BV(PIN_TX);
    _delay_us(BIT_US);
    c >>= 1;
  }
  PORTB |= _BV(PIN_TX); _delay_us(BIT_US);             // stop
  SREG = sreg;
}
static void txStr(const char *s) { while (*s) txByte((uint8_t)*s++); }
static void txNum(uint16_t v) {
  char b[6]; uint8_t i = 0;
  do { b[i++] = '0' + (v % 10); v /= 10; } while (v);
  while (i) txByte(b[--i]);
}
#define DBG(s)  txStr(s)
#define DBGN(v) txNum(v)
#else
#define DBG(s)  do { } while (0)
#define DBGN(v) do { } while (0)
#endif

/* ===============================  Capteurs  ================================= */
static void adcInit(void) {
  ADMUX  = RAIN_ADC_MUX;                                  // réf. VCC, ADC3
  DIDR0 |= _BV(ADC3D);                                    // tampon numérique off
}
static uint16_t adcRead4(uint8_t admux) {
  power_adc_enable();
  ADMUX  = admux;
  ADCSRA = _BV(ADEN) | _BV(ADPS2) | _BV(ADPS1);           // 8 MHz/64 = 125 kHz
  if (admux != RAIN_ADC_MUX) _delay_ms(2);                // réf. 1,1 V : stabilisation
  ADCSRA |= _BV(ADSC); while (ADCSRA & _BV(ADSC));        // 1re conversion jetée
  uint16_t sum = 0;
  for (uint8_t i = 0; i < 4; i++) {
    ADCSRA |= _BV(ADSC); while (ADCSRA & _BV(ADSC));
    sum += ADC;
  }
  ADCSRA = 0;                                             // ADC off avant sommeil
  power_adc_disable();
  return sum >> 2;
}

/* Capteur de température interne : réf. 1,1 V, MUX 1111 (ADC4).
 * Datasheet : ≈ 300 LSB à 25 °C, ≈ 1 LSB/°C. Précision ± 10 °C sans étalonnage
 * => TEMP_OFFSET_C (comparer « T= » du moniteur série à un thermomètre). */
#define TEMP_ADMUX (_BV(REFS1) | 0x0F)
static int8_t readTempC(void) {
  int16_t t = (int16_t)adcRead4(TEMP_ADMUX) - 275 + TEMP_OFFSET_C;
  if (t < -40) t = -40;
  if (t > 125) t = 125;
  return (int8_t)t;
}

typedef struct { uint8_t day; uint16_t rain; int8_t temp; } Sample;

static Sample readSensors(void) {
  Sample s;
  PORTB |= _BV(PIN_SENS_PWR);                             // capteurs ON
  for (uint8_t i = 0; i < SENSOR_WARMUP_MS / 10; i++) { _delay_ms(10); wdt_reset(); }
  uint8_t ldr = (PINB & _BV(PIN_LDR)) ? 1 : 0;
  s.day  = LDR_DAY_IS_LOW ? !ldr : ldr;
  s.rain = adcRead4(RAIN_ADC_MUX);
  PORTB &= ~_BV(PIN_SENS_PWR);                            // capteurs OFF
  s.temp = readTempC();
  return s;
}

/* =============================  Watchdog / sommeil  ======================== */
static volatile uint8_t g_tick = 0;
ISR(WDT_vect) { g_tick = 1; }   // WDIE est effacé par le matériel : c'est la
                                 // boucle principale qui le réarme. Si elle se
                                 // bloque, le timeout suivant => RESET.

static void wdtArm1s(void) {
  cli();
  wdt_reset();
  WDTCR = _BV(WDCE) | _BV(WDE);
  WDTCR = _BV(WDIE) | _BV(WDE) | _BV(WDP2) | _BV(WDP1);   // ~1 s, interr.+reset
  sei();
}

static void sleepUntilTick(void) {
  set_sleep_mode(SLEEP_MODE_PWR_DOWN);
  cli();
  if (!g_tick) { sleep_enable(); sei(); sleep_cpu(); sleep_disable(); }
  sei();
}

/* ==============================  Logique harpe  ============================ */
enum State : uint8_t { ST_NIGHT, ST_RUN, ST_RAIN, ST_DRYING, ST_REST, ST_COLD, ST_HOT, ST_FAULT };
static const char *const STATE_NAME[] = { "NUIT", "MARCHE", "PLUIE", "SECHAGE", "REPOS",
                                          "FROID", "CHAUD", "DEFAUT LDR" };

static uint8_t  isDay       = 0;      // jour confirmé (débuté en NUIT = sûr)
static uint16_t dayRunS     = 0;      // durée de jour (ou nuit) continue
static uint8_t  isRaining   = 0;
static uint16_t rainMin     = 1023;
static uint16_t dryingS     = 0;
#if RUN_MAX_MIN > 0
static uint16_t runS        = 0;      // temps de marche (repos thermique)
#endif
static uint16_t restS       = 0;
static uint16_t dayLenS     = 0;      // secondes du « jour » en cours (< 60)
static uint16_t dayLenMin   = 0;      // minutes du « jour » en cours
static uint8_t  ldrFault    = 0;      // LDR bloqué sur « jour »
static uint8_t  rainShort   = 0;      // plaque pluie en court-circuit
static uint8_t  isCold      = 0;
static uint8_t  isHot       = 0;
static uint8_t  state       = ST_NIGHT;
static uint8_t  sampleCnt   = 0;
static Sample   last        = {0, 1023, 20};

static void evaluate(void) {
  /* --- Jour/nuit avec anti-rebond asymétrique --- */
  if (last.day != isDay) {
    dayRunS += SAMPLE_PERIOD_S;
    if (dayRunS >= (last.day ? DAY_CONFIRM_S : NIGHT_CONFIRM_S)) {
      isDay = last.day; dayRunS = 0;
    }
  } else dayRunS = 0;

  /* --- Diagnostic LDR : un « jour » de plus de LDR_MAX_DAY_H est impossible.
   *     Défaut verrouillé jusqu'à la prochaine nuit réellement vue. --- */
  if (isDay) {
    dayLenS += SAMPLE_PERIOD_S;
    if (dayLenS >= 60) { dayLenS -= 60; if (dayLenMin < 0xFFFF) dayLenMin++; }
    if (dayLenMin >= (uint16_t)LDR_MAX_DAY_H * 60U) ldrFault = 1;
  } else { dayLenS = 0; dayLenMin = 0; ldrFault = 0; }

  /* --- Diagnostic pluie : 0 V franc = plaque ou câble en court-circuit.
   *     Côté sûr : la valeur basse est déjà vue comme PLUIE (booster coupé). --- */
  rainShort = (last.rain < RAIN_SHORT_BELOW);

  /* --- Température avec hystérésis (2 °C froid, 10 °C chaud) --- */
#if TEMP_ENABLED
  if (last.temp < TEMP_MIN_C) isCold = 1;
  else if (last.temp >= TEMP_MIN_C + 2) isCold = 0;
  if (last.temp > TEMP_MAX_C) isHot = 1;
  else if (last.temp <= TEMP_MAX_C - 10) isHot = 0;
#endif

  /* --- Pluie avec hystérésis sur le minimum vu --- */
#if RAIN_ENABLED
  if (!isRaining) {
    if (last.rain < RAIN_WET_BELOW) { isRaining = 1; rainMin = last.rain; }
  } else {
    if (last.rain < rainMin) rainMin = last.rain;
    if (last.rain > rainMin + RAIN_DRY_HYST) {
      isRaining = 0; rainMin = 1023; dryingS = DRYING_DELAY_S;
    }
  }
#endif
  if (isRaining) dryingS = 0;
  else if (dryingS >= SAMPLE_PERIOD_S) dryingS -= SAMPLE_PERIOD_S;
  else dryingS = 0;

  /* --- Repos thermique éventuel --- */
#if RUN_MAX_MIN > 0
  if (restS) { restS = (restS > SAMPLE_PERIOD_S) ? restS - SAMPLE_PERIOD_S : 0; }
#endif

  /* --- Décision (ordre = priorité de sûreté) --- */
  if (!isDay)            state = ST_NIGHT;
  else if (ldrFault)     state = ST_FAULT;
  else if (isRaining)    state = ST_RAIN;
  else if (dryingS)      state = ST_DRYING;
  else if (isHot)        state = ST_HOT;
  else if (isCold)       state = ST_COLD;
  else if (restS)        state = ST_REST;
  else                   state = ST_RUN;

#if RUN_MAX_MIN > 0
  if (state == ST_RUN) {
    runS += SAMPLE_PERIOD_S;
    if (runS >= (uint16_t)RUN_MAX_MIN * 60U) { runS = 0; restS = (uint16_t)REST_MIN * 60U; state = ST_REST; }
  } else if (state != ST_REST) runS = 0;
#endif
}

static void report(void) {
  DBG("Lum="); DBG(last.day ? "jour" : "nuit");
  DBG(" Pluie="); DBGN(last.rain);
  DBG(isRaining ? "(mouille)" : "(sec)");
  if (rainShort) DBG("(COURT-CIRCUIT?)");
  DBG(" T="); if (last.temp < 0) { DBG("-"); DBGN((uint16_t)(-last.temp)); } else DBGN((uint16_t)last.temp);
  DBG("C");
  if (dryingS) { DBG(" sechage="); DBGN(dryingS); DBG("s"); }
  if (restS)   { DBG(" repos=");   DBGN(restS);   DBG("s"); }
  DBG(" => "); DBG(STATE_NAME[state]);
  DBG("\r\n");
}

/* ==================================  Setup  ================================= */
void setup(void) {
  /* 1) Sorties dans un état sûr avant toute chose */
  PORTB = _BV(PIN_TX) | _BV(PIN_LDR);          // TX au repos HAUT, pull-up LDR
  DDRB  = _BV(PIN_BOOST) | _BV(PIN_TX) | _BV(PIN_SENS_PWR);
  boosterSet(0);

  /* 2) Économie d'énergie : périphériques inutiles coupés */
  ACSR |= _BV(ACD);                            // comparateur analogique off
  power_usi_disable();
  power_timer1_disable();
  adcInit();

  DBG("\r\n== OpenHarpe v1.1 - beepollen.fr ==  reset: ");
  if (g_resetCause & _BV(WDRF))  DBG("WATCHDOG ");
  if (g_resetCause & _BV(BORF))  DBG("BROWN-OUT ");
  if (g_resetCause & _BV(EXTRF)) DBG("EXTERNE ");
  if (g_resetCause & _BV(PORF))  DBG("MISE SOUS TENSION");
  DBG("\r\n");

  wdtArm1s();
}

/* ================================  Boucle  ================================= */
void loop(void) {
  /* 1) Mesure périodique + décision */
  if (sampleCnt == 0) {
    last = readSensors();
    evaluate();
    report();
  }
  if (++sampleCnt >= SAMPLE_PERIOD_S) sampleCnt = 0;

  /* 2) Pilotage du booster pendant ~1 s */
  g_tick = 0;
  wdtArm1s();                                  // réarme WDIE (preuve de vie)
  if (state != ST_RUN) {
    boosterSet(0);
    sleepUntilTick();
  } else {
#if BOOST_MODE_PULSED
    for (uint16_t t = 0; t < 1000; t += PULSE_ON_MS + PULSE_OFF_MS) {
      boosterSet(1); _delay_ms(PULSE_ON_MS);
      boosterSet(0);
      for (uint16_t k = 0; k < PULSE_OFF_MS; k += 10) { _delay_ms(10); wdt_reset(); }
    }
    g_tick = 1;
#else
    boosterSet(1);                             // continu : la sortie reste HAUTE
    sleepUntilTick();                          // pendant le sommeil
#endif
  }
}
