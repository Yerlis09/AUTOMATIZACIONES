const PUBLIC_KEY = `
-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAyOWiqqPTuM7BO4Pfo02M
BAPrunvptB3Y0RFjDKHpBBfFq+RxAgd8tmn/KNPnDHCaDeclWi6hv22e6TslQ59l
WMzJ+WsBlorsVlhc1u4lhn6VWI4kaky3SWWfoz8Ly5I2n1lfrNf03ZQb/Q7xs18h
8lAHx4/TOh/5wQhD/KLmSrDYwGa2ZG7OBdYt7mM/7VUHSdw2NdkAUcrrZSG555RY
EvLJcChyjkfwjmeGBsBMpForrfkfAWqlTx3C/NJCwdL5y9jeKSrSN/U3w9DbdVW1
3gg7swJAwotG8Yt5sPdGFPYj1wsTTrGcPlVXrXSKdHxs7sBP1Cuj+SXw/QZl8YxN
TwIDAQAB
-----END PUBLIC KEY-----
`.trim();

export async function encryptWithPublicKey(plainText: string): Promise<string | null> {
  try {
    // 1. Quitar encabezados y espacios
    const pemHeader = "-----BEGIN PUBLIC KEY-----";
    const pemFooter = "-----END PUBLIC KEY-----";
    const pemContents = PUBLIC_KEY.replace(pemHeader, "").replace(pemFooter, "").replace(/\s/g, "");

    // 2. Convertir de Base64 a ArrayBuffer
    const binaryDer = Uint8Array.from(atob(pemContents), (c) => c.charCodeAt(0));

    // 3. Importar la clave pública
    const key = await window.crypto.subtle.importKey(
      "spki",
      binaryDer.buffer,
      {
        name: "RSA-OAEP",
        hash: "SHA-256",
      },
      false,
      ["encrypt"],
    );

    // 4. Codificar texto plano
    const encoded = new TextEncoder().encode(plainText);

    // 5. Encriptar usando RSA-OAEP
    const encrypted = await window.crypto.subtle.encrypt({ name: "RSA-OAEP" }, key, encoded);

    // 6. Pasar de ArrayBuffer a Base64
    const base64Encrypted = btoa(String.fromCharCode(...new Uint8Array(encrypted)));

    return base64Encrypted;
  } catch (error) {
    console.error("Error en la encriptación:", error);
    return null;
  }
}
