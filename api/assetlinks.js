export default function handler(req, res) {
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.status(200).json([
    {
      "relation": ["delegate_permission/common.handle_all_urls"],
      "target": {
        "namespace": "android_app",
        "package_name": "app.vercel.smarttradezonesignal.twa",
        "sha256_cert_fingerprints": [
          "83:50:EF:FE:AA:08:28:0E:D4:E6:D1:84:90:CB:B4:88:E2:91:7D:49:71:0C:5A:6F:B6:34:9F:29:88:DA:F1:3C"
        ]
      }
    }
  ]);
}
