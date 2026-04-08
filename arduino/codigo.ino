 #include <Wire.h>
#include <Adafruit_BMP085.h>   // ← ESSA
#include "DHT.h"

#define DHTPIN 2
#define DHTTYPE DHT22

DHT dht(DHTPIN, DHTTYPE);
Adafruit_BMP085 bmp;

void setup() {
  Serial.begin(9600);
  dht.begin();

  if (!bmp.begin()) {
    Serial.println("Erro no BMP180!");
    while (1);
  }
}

void loop() {
  float temp = dht.readTemperature();
  float umid = dht.readHumidity();
  float pressao = bmp.readPressure() / 100.0; // hPa

  if (!isnan(temp) && !isnan(umid)) {
    Serial.print("{");
    Serial.print("\"temperatura\":"); Serial.print(temp);
    Serial.print(",\"umidade\":"); Serial.print(umid);
    Serial.print(",\"pressao\":"); Serial.print(pressao);
    Serial.println("}");
  }

  delay(5000);
}