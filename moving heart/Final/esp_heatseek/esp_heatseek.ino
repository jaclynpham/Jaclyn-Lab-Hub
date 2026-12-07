#include <WiFi.h>
#include <Wire.h>
#include <Adafruit_AMG88xx.h>
#include <Adafruit_PWMServoDriver.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// ============================================================
// CONFIGURATION
// ============================================================

const char* WIFI_SSID = "RedRover";

// PCA9685
const int PCA_ADDRESS = 0x40;
const int SERVO_CH = 0;
const int SERVO_FREQ = 50;

const int PULSE_MIN = 1000;
const int PULSE_MAX = 2000;

// Servo movement
const int SERVO_MIN = 0;
const int SERVO_MAX = 120;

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

// Thermal visualization range (Celsius)
const float TEMP_MIN = 20.0;
const float TEMP_MAX = 35.0;

// WiFi reconnection
const unsigned long WIFI_RETRY_INTERVAL = 15000;

unsigned long lastWifiRetry = 0;
bool wifiWasConnected = false;

// ============================================================
// HARDWARE
// ============================================================

Adafruit_AMG88xx sensor;

Adafruit_PWMServoDriver pwm =
    Adafruit_PWMServoDriver(PCA_ADDRESS);

Adafruit_SSD1306 display(
  SCREEN_WIDTH,
  SCREEN_HEIGHT,
  &Wire,
  -1
);

bool oledReady = false;

float pixels[64];

int currentAngle = -1;
int cycle = 0;

struct HeatResult {
  int angle;
  float temperature;
};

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
    delay(5);
  }
}

// ============================================================
// SERVO CONTROL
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

  pwm.writeMicroseconds(SERVO_CH, pulse);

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

// Ordered dithering matrix.
// Simulates grayscale on a monochrome OLED.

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

// Convert temperature into a dithered pixel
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

// Draw one vertical thermal slice at the current angle
void drawPanoramaSlice(int angle) {
  if (!oledReady) return;

  // Map servo angle to horizontal OLED position
  int centerX = map(
    angle,
    SERVO_MIN,
    SERVO_MAX,
    0,
    SCREEN_WIDTH - 1
  );

  // Width covered by each scan step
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

  // Extract the two center columns of the thermal array
  float verticalTemps[8];

  for (int row = 0; row < 8; row++) {
    float left = pixels[row * 8 + 3];
    float right = pixels[row * 8 + 4];

    verticalTemps[row] = (left + right) / 2.0f;
  }

  // Interpolate 8 thermal rows into 32 OLED rows
  for (int y = 0; y < SCREEN_HEIGHT; y++) {

    float sensorY =
        y * 7.0f / (SCREEN_HEIGHT - 1);

    int row0 = floor(sensorY);
    int row1 = min(row0 + 1, 7);

    float fraction = sensorY - row0;

    float temp =
        verticalTemps[row0] * (1.0f - fraction) +
        verticalTemps[row1] * fraction;

    // Fill the horizontal slice
    for (int x = xStart; x <= xEnd; x++) {
      drawThermalPixel(x, y, temp);
    }
  }

  // Update OLED after each measurement
  display.display();
}

// Mark the hottest detected angle after scanning
void markTarget(int angle) {
  if (!oledReady) return;

  int x = map(
    angle,
    SERVO_MIN,
    SERVO_MAX,
    0,
    SCREEN_WIDTH - 1
  );

  // Small inverted triangle at the top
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

  // Add this angle's thermal data to the panorama
  drawPanoramaSlice(angle);

  Serial.printf(
    "Angle: %3d deg | Center: %5.1f C | "
    "Best: %5.1f C at %d deg\n",
    angle,
    temp,
    best.temperature,
    best.angle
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

  // Clear previous thermal panorama
  clearPanorama();

  // Quickly reposition to nearest endpoint
  moveFast(startAngle);

  // Single directional sweep
  for (
    int angle = startAngle;
    forward ? angle <= endAngle : angle >= endAngle;
    angle += step
  ) {
    scanAngle(angle, best);
  }

  // Ensure endpoint is scanned
  if (currentAngle != endAngle) {
    scanAngle(endAngle, best);
  }

  // Indicate hottest detected direction on OLED
  markTarget(best.angle);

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
  delay(2000);

  Serial.println("\nStarting heat-seeking robot...");

  initWiFi();

  // Initialize shared I2C bus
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

      while (true) {
        waitMs(1000);
      }
    }
  }

  delay(500);

  Serial.println("AMG8833 initialized.");

  // Initialize PCA9685
  Serial.println("Initializing PCA9685...");

  if (!pwm.begin()) {
    Serial.println("ERROR: PCA9685 not found!");

    while (true) {
      waitMs(1000);
    }
  }

  pwm.setPWMFreq(SERVO_FREQ);
  waitMs(100);

  Serial.println("PCA9685 initialized.");

  moveServo(SERVO_MIN);
  waitMs(SETTLE_TIME);

  clearPanorama();

  Serial.println("System ready.");
}

// ============================================================
// MAIN LOOP
// ============================================================

void loop() {
  updateWiFi();

  cycle++;

  Serial.printf(
    "\n========== CYCLE %d ==========\n",
    cycle
  );

  HeatResult best = scanForHeat();

  Serial.printf(
    "\nOrienting to %d deg...\n",
    best.angle
  );

  moveSmooth(best.angle);
  waitMs(SETTLE_TIME);

  Serial.printf(
    "LOCKED: %d deg | %.1f C\n",
    best.angle,
    best.temperature
  );

  Serial.println("Holding for 5 seconds...");

  // Keep completed panorama visible while locked
  waitMs(LOCK_TIME);
}