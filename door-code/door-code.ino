#include <ESP8266WiFi.h>
#include <WiFiClientSecure.h>
#include <ESP8266HTTPClient.h>
#include <ArduinoJson.h>
#include <ESP8266WebServer.h>
#include <ESP8266mDNS.h>
#include <Updater.h>

// Wemos D1 mini. In the IDE pick "LOLIN(WEMOS) D1 R2 & mini".
// D1 is GPIO5. D2 is GPIO4. Neither pin is a boot strap.
#ifndef D1
#define D1 5
#endif
#ifndef D2
#define D2 4
#endif

// Limit switch closes to ground. Internal pull-up makes the open pin HIGH.
// LOW means the tongue is up and holding the feeler.
#define DOOR_SWITCH_PIN D1
// Relay module jumper on H. DC+ is the D1 mini 5V pin, DC- is GND.
// HIGH is 3.3 V and turns the coil on. LOW leaves it off.
#define RELAY_PIN D2

const char* host = "REPLACE_ME";
const char* ssid = "REPLACE_ME";
const char* password = "REPLACE_ME";
const char* slackWebhook = "REPLACE_ME";
const char* otaUser = "REPLACE_ME";
const char* otaPassword = "REPLACE_ME";

int doorSwitch = HIGH;
int lastReading = HIGH;
int doorState = 0;
unsigned long lastDebounceTime = 0;
unsigned long lastWifiTry = 0;
const unsigned long debounceDelay = 500;
bool authenticated = false;

ESP8266WebServer server(80);

/*
 * Login page
 */

const char* loginIndex =
  "<form method='POST' action='/login'>"
  "<table width='20%' bgcolor='A09F9F' align='center'>"
  "<tr>"
  "<td colspan=2>"
  "<center><font size=4><b>Door ESP8266</b></font></center>"
  "<br>"
  "</td>"
  "</tr>"
  "<tr>"
  "<td>Username:</td>"
  "<td><input type='text' size=25 name='userid'><br></td>"
  "</tr>"
  "<tr>"
  "<td>Password:</td>"
  "<td><input type='Password' size=25 name='pwd'><br></td>"
  "</tr>"
  "<tr>"
  "<td><input type='submit' value='Login'></td>"
  "<td></td>"
  "</tr>"
  "</table>"
  "</form>";

/*
 * Server Index Page
 */

const char* serverIndex =
  "<script src='https://ajax.googleapis.com/ajax/libs/jquery/3.2.1/jquery.min.js'></script>"
  "<form method='POST' action='#' enctype='multipart/form-data' id='upload_form'>"
  "<input type='file' name='update'>"
  "<input type='submit' value='Update'>"
  "</form>"
  "<div id='prg'>progress: 0%</div>"
  "<script>"
  "$('form').submit(function(e){"
  "e.preventDefault();"
  "var form = $('#upload_form')[0];"
  "var data = new FormData(form);"
  " $.ajax({"
  "url: '/update',"
  "type: 'POST',"
  "data: data,"
  "contentType: false,"
  "processData:false,"
  "xhr: function() {"
  "var xhr = new window.XMLHttpRequest();"
  "xhr.upload.addEventListener('progress', function(evt) {"
  "if (evt.lengthComputable) {"
  "var per = evt.loaded / evt.total;"
  "$('#prg').html('progress: ' + Math.round(per*100) + '%');"
  "}"
  "}, false);"
  "return xhr;"
  "},"
  "success:function(d, s) {"
  "console.log('success!')"
  "},"
  "error: function (a, b, c) {"
  "}"
  "});"
  "});"
  "</script>";

// Tongue up (switch closed) energizes the relay. Released leaves it off.
void setRelayForSwitch(int reading) {
  digitalWrite(RELAY_PIN, reading == LOW ? HIGH : LOW);
}

void connectWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  Serial.print("Connecting");
  unsigned long started = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - started < 15000) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("");
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Connected to ");
    Serial.println(ssid);
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("WiFi not up yet. Switch and relay still run.");
  }
}

/*
 * setup function
 */
void setup(void) {
  Serial.begin(115200);

  // Drive the relay off before the pin can float the opto input.
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
  pinMode(DOOR_SWITCH_PIN, INPUT_PULLUP);
  delay(20);
  doorSwitch = digitalRead(DOOR_SWITCH_PIN);
  lastReading = doorSwitch;
  // doorState 0 is locked (tongue up). 1 is unlocked. Match it now so boot
  // does not send a Slack message for a state that was already true.
  doorState = (doorSwitch == LOW) ? 0 : 1;
  setRelayForSwitch(doorSwitch);
  Serial.print("Switch ");
  Serial.print(doorSwitch == LOW ? "LOW tongue up" : "HIGH tongue down");
  Serial.print(", relay ");
  Serial.println(doorSwitch == LOW ? "ON" : "OFF");

  connectWifi();

  if (MDNS.begin(host)) {
    Serial.println("mDNS responder started");
  } else {
    Serial.println("Error setting up MDNS responder");
  }

  server.on("/", HTTP_GET, []() {
    server.sendHeader("Connection", "close");
    server.send(200, "text/html", loginIndex);
  });
  server.on("/login", HTTP_POST, []() {
    if (server.arg("userid") == otaUser && server.arg("pwd") == otaPassword) {
      authenticated = true;
      server.sendHeader("Connection", "close");
      server.send(200, "text/html", serverIndex);
    } else {
      server.send(401, "text/plain", "Authentication failed");
    }
  });
  server.on("/serverIndex", HTTP_GET, []() {
    if (!authenticated) {
      server.send(401, "text/plain", "Not authenticated");
      return;
    }
    server.sendHeader("Connection", "close");
    server.send(200, "text/html", serverIndex);
  });
  server.on(
    "/update", HTTP_POST, []() {
      if (!authenticated) {
        server.send(401, "text/plain", "Not authenticated");
        return;
      }
      server.sendHeader("Connection", "close");
      server.send(200, "text/plain", (Update.hasError()) ? "FAIL" : "OK");
      delay(200);
      ESP.restart();
    },
    []() {
      if (!authenticated) {
        return;
      }
      HTTPUpload& upload = server.upload();
      if (upload.status == UPLOAD_FILE_START) {
        Serial.printf("Update: %s\n", upload.filename.c_str());
        // ESP8266 has no UPDATE_SIZE_UNKNOWN. Leave one sector and align.
        size_t sketchSpace = (ESP.getFreeSketchSpace() - 0x1000) & 0xFFFFF000;
        if (!Update.begin(sketchSpace)) {
          Update.printError(Serial);
        }
      } else if (upload.status == UPLOAD_FILE_WRITE) {
        if (Update.write(upload.buf, upload.currentSize) != upload.currentSize) {
          Update.printError(Serial);
        }
      } else if (upload.status == UPLOAD_FILE_END) {
        if (Update.end(true)) {
          Serial.printf("Update Success: %u\nRebooting...\n", upload.totalSize);
        } else {
          Update.printError(Serial);
        }
      }
    });
  server.begin();
  Serial.println("Server started");
}

void sendSlackMessage(String message) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Slack skipped, WiFi down");
    return;
  }

  WiFiClientSecure client;
  client.setInsecure();

  HTTPClient http;
  JsonDocument doc;
  doc["text"] = message;

  String json;
  serializeJson(doc, json);

  http.begin(client, slackWebhook);
  http.addHeader("Content-Type", "application/json");
  int code = http.POST(json);
  Serial.print("Slack ");
  Serial.println(code);
  http.end();
}

void loop(void) {
  server.handleClient();
  MDNS.update();

  if (WiFi.status() != WL_CONNECTED && millis() - lastWifiTry > 10000) {
    lastWifiTry = millis();
    Serial.println("WiFi disconnected, reconnecting...");
    WiFi.reconnect();
  }

  int reading = digitalRead(DOOR_SWITCH_PIN);

  if (reading != lastReading) {
    lastDebounceTime = millis();
  }

  if ((millis() - lastDebounceTime) > debounceDelay && reading != doorSwitch) {
    doorSwitch = reading;
    setRelayForSwitch(doorSwitch);

    if (doorSwitch == HIGH && doorState == 0) {
      doorState = 1;
      Serial.println("tongue down, door UNLOCKED, relay OFF");
      sendSlackMessage("The front door was unlocked! Come on in!");
    } else if (doorSwitch == LOW && doorState == 1) {
      doorState = 0;
      Serial.println("tongue up, door locked, relay ON");
      sendSlackMessage("The front door was locked, bye everyone!");
    }
  }

  lastReading = reading;
  delay(50);
}
