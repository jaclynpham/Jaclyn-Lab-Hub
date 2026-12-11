#include <WiFi.h>
#include <Wire.h>
#include <Adafruit_AMG88xx.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// ============================================================
// CONFIGURATION
// ============================================================

const char* WIFI_SSID = "RedRover";

// DRV8833 motor driver
#define AIN1 5
#define AIN2 6
#define BIN1 9
#define BIN2 10

// Change to -1 if a motor is mounted in reverse
#define MOTOR_A_DIR 1
#define MOTOR_B_DIR 1

// Driving configuration
const int BASE_SPEED = 200;
const float TURN_STRENGTH = 1.0;

// Direct servo PWM
const int SERVO_PIN = 11;
const int SERVO_FREQ = 50;
const int PWM_RESOLUTION = 14;

const int PULSE_MIN = 1000;
const int PULSE_MAX = 2000;
const int PWM_PERIOD_US = 20000;

// Servo movement
const int SERVO_MIN = 0;
const int SERVO_MAX = 120;
const int SERVO_CENTER = 60;

const int SWEEP_STEP = 4;
const int SWEEP_DELAY = 120;
const int MOVE_DELAY = 15;
const int SETTLE_TIME = 300;
const int FAST_SETTLE_TIME = 300;

const int LOCK_TIME = 5000;

// OLED
const int SCREEN_WIDTH = 128;
const int SCREEN_HEIGHT = 32;
const int OLED_ADDRESS = 0x3C;

// Thermal visualization
const float TEMP_MIN = 22.0;
const float TEMP_MAX = 32.0;

// WiFi reconnection
const unsigned long WIFI_RETRY_INTERVAL = 15000;

unsigned long lastWifiRetry = 0;
bool wifiWasConnected = false;

// ============================================================
// HARDWARE
// ============================================================

Adafruit_AMG88xx sensor;

Adafruit_SSD1306 display(
  SCREEN_WIDTH,
  SCREEN_HEIGHT,
  &Wire,
  -1
);

bool oledReady = false;

float pixels[64];

int currentAngle = -1;
int targetAngle = SERVO_CENTER;
int cycle = 0;

int speedA = 0;
int speedB = 0;

// Serial emergency stop
bool drivingEnabled = true;
bool targetAvailable = false;

struct HeatResult {
  int angle;
  float temperature;
};

// ============================================================
// DC MOTOR CONTROL
// ============================================================

void motor(int pin1, int pin2, int speed) {
  speed = constrain(speed, -255, 255);

  if (speed > 0) {
    analogWrite(pin2, 0);
    analogWrite(pin1, speed);
  }
  else if (speed < 0) {
    analogWrite(pin1, 0);
    analogWrite(pin2, -speed);
  }
  else {
    analogWrite(pin1, 0);
    analogWrite(pin2, 0);
  }
}

void drive(int left, int right) {
  speedA = constrain(left, -255, 255);
  speedB = constrain(right, -255, 255);

  motor(AIN1, AIN2, speedA * MOTOR_A_DIR);
  motor(BIN1, BIN2, speedB * MOTOR_B_DIR);

  Serial.printf(
    "DRIVE | Left: %d | Right: %d\n",
    speedA,
    speedB
  );
}

void stopMotors() {
  drive(0, 0);
}

// Convert heat direction into differential wheel speeds
void driveTowardHeat(int angle) {
  if (!drivingEnabled) {
    stopMotors();
    return;
  }

  angle = constrain(angle, SERVO_MIN, SERVO_MAX);

  // -1 = far right
  //  0 = straight forward
  // +1 = far left
  float steering =
      (angle - SERVO_CENTER) /
      (float)SERVO_CENTER;

  steering = constrain(steering, -1.0f, 1.0f);

  int left = BASE_SPEED;
  int right = BASE_SPEED;

  if (steering < 0) {

    // Heat is on the right:
    // slow down right motor
    right = round(
      BASE_SPEED *
      (1.0f + steering * TURN_STRENGTH)
    );

  } else if (steering > 0) {

    // Heat is on the left:
    // slow down left motor
    left = round(
      BASE_SPEED *
      (1.0f - steering * TURN_STRENGTH)
    );
  }

  left = constrain(left, 0, 255);
  right = constrain(right, 0, 255);

  Serial.printf(
    "\nNEW MOVEMENT TARGET: %d deg\n",
    angle
  );

  drive(left, right);
}

// ============================================================
// SERIAL SAFETY CONTROL
// ============================================================

void updateSerial() {
  while (Serial.available()) {
    char c = Serial.read();

    if (c == 's' || c == 'S') {
      drivingEnabled = false;
      stopMotors();

      Serial.println("DRIVING DISABLED");
    }

    if (c == 'g' || c == 'G') {
      drivingEnabled = true;

      Serial.println("DRIVING ENABLED");

      if (targetAvailable) {
        driveTowardHeat(targetAngle);
      }
    }
  }
}

// ============================================================
// WIFI
// ============================================================

void initWiFi() {
  Serial.println("Connecting to RedRover...");

  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID);

  lastWifiRetry = millis();

  Serial.print("MAC address: ");
  Serial.println(WiFi.macAddress());
}

void updateWiFi() {
  bool connected = WiFi.status() == WL_CONNECTED;

  if (connected && !wifiWasConnected) {
    Serial.println("\nWiFi connected!");

    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
  }

  if (!connected) {
    if (wifiWasConnected) {
      Serial.println("WiFi disconnected.");
    }

    if (millis() - lastWifiRetry >= WIFI_RETRY_INTERVAL) {
      lastWifiRetry = millis();

      Serial.println("Retrying WiFi...");
      WiFi.reconnect();
    }
  }

  wifiWasConnected = connected;
}

void waitMs(unsigned long duration) {
  unsigned long start = millis();

  while (millis() - start < duration) {
    updateWiFi();
    updateSerial();
    delay(5);
  }
}

// ============================================================
// DIRECT SERVO CONTROL
// ============================================================

void moveServo(int angle) {
  angle = constrain(angle, SERVO_MIN, SERVO_MAX);

  int pulse = map(
    angle,
    0,
    180,
    PULSE_MIN,
    PULSE_MAX
  );

  uint32_t maxDuty =
      (1UL << PWM_RESOLUTION) - 1;

  uint32_t duty =
      (uint32_t)pulse * maxDuty / PWM_PERIOD_US;

  ledcWrite(SERVO_PIN, duty);

  currentAngle = angle;
}

void moveFast(int target) {
  target = constrain(target, SERVO_MIN, SERVO_MAX);

  if (currentAngle == target) {
    return;
  }

  moveServo(target);
  waitMs(FAST_SETTLE_TIME);
}

void moveSmooth(int target) {
  target = constrain(target, SERVO_MIN, SERVO_MAX);

  if (currentAngle == -1) {
    moveServo(target);
    waitMs(SETTLE_TIME);
    return;
  }

  while (currentAngle != target) {
    int step = target > currentAngle ? 1 : -1;

    moveServo(currentAngle + step);
    waitMs(MOVE_DELAY);
  }
}

// ============================================================
// THERMAL CAMERA
// ============================================================

void readThermal() {
  sensor.readPixels(pixels);
}

float centerTemperature() {
  float temp = pixels[27];

  temp = max(temp, pixels[28]);
  temp = max(temp, pixels[35]);
  temp = max(temp, pixels[36]);

  return temp;
}

// ============================================================
// OLED THERMAL PANORAMA
// ============================================================

const uint8_t bayerMatrix[4][4] = {
  { 0,  8,  2, 10},
  {12,  4, 14,  6},
  { 3, 11,  1,  9},
  {15,  7, 13,  5}
};

void clearPanorama() {
  if (!oledReady) return;

  display.clearDisplay();
  display.display();
}

void drawThermalPixel(int x, int y, float temp) {
  float normalized =
      (temp - TEMP_MIN) / (TEMP_MAX - TEMP_MIN);

  normalized = constrain(normalized, 0.0f, 1.0f);

  float brightness = normalized * 16.0f;

  int threshold = bayerMatrix[y % 4][x % 4];

  bool white = brightness > threshold;

  display.drawPixel(
    x,
    y,
    white ? SSD1306_WHITE : SSD1306_BLACK
  );
}

void drawPanoramaSlice(int angle) {
  if (!oledReady) return;

  float halfStep = SWEEP_STEP / 2.0f;

  float leftAngle = max(
    (float)SERVO_MIN,
    angle - halfStep
  );

  float rightAngle = min(
    (float)SERVO_MAX,
    angle + halfStep
  );

  int xStart = round(
    (leftAngle - SERVO_MIN) *
    (SCREEN_WIDTH - 1) /
    (SERVO_MAX - SERVO_MIN)
  );

  int xEnd = round(
    (rightAngle - SERVO_MIN) *
    (SCREEN_WIDTH - 1) /
    (SERVO_MAX - SERVO_MIN)
  );

  xStart = constrain(xStart, 0, SCREEN_WIDTH - 1);
  xEnd = constrain(xEnd, 0, SCREEN_WIDTH - 1);

  float verticalTemps[8];

  for (int row = 0; row < 8; row++) {
    float left = pixels[row * 8 + 3];
    float right = pixels[row * 8 + 4];

    verticalTemps[row] = (left + right) / 2.0f;
  }

  for (int y = 0; y < SCREEN_HEIGHT; y++) {

    float sensorY =
        y * 7.0f / (SCREEN_HEIGHT - 1);

    int row0 = floor(sensorY);
    int row1 = min(row0 + 1, 7);

    float fraction = sensorY - row0;

    float temp =
        verticalTemps[row0] * (1.0f - fraction) +
        verticalTemps[row1] * fraction;

    for (int x = xStart; x <= xEnd; x++) {
      drawThermalPixel(x, y, temp);
    }
  }

  display.display();
}

void markTarget(int angle) {
  if (!oledReady) return;

  int x = map(
    angle,
    SERVO_MIN,
    SERVO_MAX,
    0,
    SCREEN_WIDTH - 1
  );

  for (int y = 0; y < 5; y++) {
    int halfWidth = 4 - y;

    for (int dx = -halfWidth; dx <= halfWidth; dx++) {
      int px = x + dx;

      if (px >= 0 && px < SCREEN_WIDTH) {
        display.drawPixel(px, y, SSD1306_INVERSE);
      }
    }
  }

  display.display();
}

// ============================================================
// HEAT SEEKING
// ============================================================

void scanAngle(int angle, HeatResult &best) {
  moveServo(angle);
  waitMs(SWEEP_DELAY);

  readThermal();

  float temp = centerTemperature();

  if (temp > best.temperature) {
    best.temperature = temp;
    best.angle = angle;
  }

  drawPanoramaSlice(angle);

  // IMPORTANT:
  // Do not update the DC motors here.
  // They retain the previous completed sweep's command.

  Serial.printf(
    "Angle: %3d deg | Center: %5.1f C | "
    "Best: %5.1f C at %d deg | "
    "Motors: %d / %d\n",
    angle,
    temp,
    best.temperature,
    best.angle,
    speedA,
    speedB
  );
}

HeatResult scanForHeat() {
  HeatResult best;

  best.angle = SERVO_MIN;
  best.temperature = -1000.0;

  int distanceToMin = abs(currentAngle - SERVO_MIN);
  int distanceToMax = abs(currentAngle - SERVO_MAX);

  bool forward = distanceToMin <= distanceToMax;

  int startAngle = forward ? SERVO_MIN : SERVO_MAX;
  int endAngle = forward ? SERVO_MAX : SERVO_MIN;
  int step = forward ? SWEEP_STEP : -SWEEP_STEP;

  Serial.println("\n================================");
  Serial.println("SCANNING FOR HEAT");
  Serial.println("================================");

  Serial.printf(
    "Current angle: %d deg\n",
    currentAngle
  );

  Serial.printf(
    "Sweep direction: %d -> %d deg\n",
    startAngle,
    endAngle
  );

  Serial.printf(
    "Maintaining motor speeds: %d / %d\n",
    speedA,
    speedB
  );

  clearPanorama();

  // Fast repositioning to nearest endpoint
  moveFast(startAngle);

  // Single directional sweep
  for (
    int angle = startAngle;
    forward ? angle <= endAngle : angle >= endAngle;
    angle += step
  ) {
    scanAngle(angle, best);
  }

  if (currentAngle != endAngle) {
    scanAngle(endAngle, best);
  }

  Serial.println("\nSCAN COMPLETE");

  Serial.printf(
    "Hottest angle: %d deg\n",
    best.angle
  );

  Serial.printf(
    "Highest temperature: %.1f C\n",
    best.temperature
  );

  return best;
}

// ============================================================
// SETUP
// ============================================================

void setup() {
  Serial.begin(115200);

  // Initialize motors and stop immediately
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  pinMode(BIN1, OUTPUT);
  pinMode(BIN2, OUTPUT);

  stopMotors();

  delay(2000);

  Serial.println("\nStarting heat-seeking robot...");

  initWiFi();

  // Initialize I2C
  Serial.println("Initializing I2C...");

  Wire.begin();
  Wire.setClock(100000);

  Serial.printf("SDA pin: %d\n", SDA);
  Serial.printf("SCL pin: %d\n", SCL);

  // Initialize OLED
  Serial.println("Initializing OLED...");

  Wire.beginTransmission(OLED_ADDRESS);

  if (Wire.endTransmission() == 0 &&
      display.begin(
        SSD1306_SWITCHCAPVCC,
        OLED_ADDRESS,
        false,
        false
      )) {

    oledReady = true;

    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.println("HEAT SEEKER");
    display.println("Initializing...");
    display.display();

    Serial.println("OLED initialized.");

  } else {
    Serial.println("WARNING: OLED not found!");
    Serial.println("Continuing without display.");
  }

  // Initialize thermal camera
  Serial.println("Initializing AMG8833...");

  if (!sensor.begin(0x69, &Wire)) {
    if (!sensor.begin(0x68, &Wire)) {

      Serial.println("ERROR: AMG8833 not found!");

      stopMotors();

      while (true) {
        waitMs(1000);
      }
    }
  }

  delay(500);

  Serial.println("AMG8833 initialized.");

  // Initialize direct servo PWM
  Serial.println("Initializing servo PWM...");

  if (!ledcAttach(
        SERVO_PIN,
        SERVO_FREQ,
        PWM_RESOLUTION
      )) {

    Serial.println("ERROR: PWM initialization failed!");

    stopMotors();

    while (true) {
      waitMs(1000);
    }
  }

  Serial.printf(
    "Servo initialized on GPIO %d\n",
    SERVO_PIN
  );

  moveServo(SERVO_MIN);
  waitMs(SETTLE_TIME);

  clearPanorama();

  Serial.println("System ready.");
  Serial.println("s = Stop driving");
  Serial.println("g = Resume driving");
  Serial.println("Waiting for first heat scan...");
}

// ============================================================
// MAIN LOOP
// ============================================================

void loop() {
  updateWiFi();
  updateSerial();

  cycle++;

  Serial.printf(
    "\n========== CYCLE %d ==========\n",
    cycle
  );

  // Complete thermal sweep while maintaining
  // previous motor commands
  HeatResult best = scanForHeat();

  // Store newly identified heat direction
  targetAngle = best.angle;
  targetAvailable = true;

  // IMMEDIATELY update DC motor speeds
  // before repositioning the servo
  driveTowardHeat(targetAngle);

  markTarget(targetAngle);

  // Reorient thermal camera
  Serial.printf(
    "\nOrienting to %d deg...\n",
    targetAngle
  );

  moveSmooth(targetAngle);
  waitMs(SETTLE_TIME);

  Serial.printf(
    "LOCKED: %d deg | %.1f C\n",
    targetAngle,
    best.temperature
  );

  Serial.printf(
    "Driving | Left: %d | Right: %d\n",
    speedA,
    speedB
  );

  Serial.println("Holding for 5 seconds...");

  // DC motors continue driving throughout the hold
  waitMs(LOCK_TIME);

  // DC motors continue driving during the next sweep.
  // Only the next completed sweep changes their speeds.
}