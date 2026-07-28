import { JSEncrypt } from "jsencrypt";

const PUBLIC_KEY = `
-----BEGIN PUBLIC KEY-----
MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCPP+NlfOS/cYdJ1dkbg3EMGY/8JJgl20p89RNUIB6zJ8O3vD1dwmR4f/zIYx9tOOMgMxm3LmlhoF2LoYuC0mUuPcnXbgY2VPVYWC73DE82Ejn31YDGz79K9ufmPiyT6Sxnx6V0PQFJIqf1SMQaSoaKdUe9BSIn0ODKC1XiBJBefwIDAQAB
-----END PUBLIC KEY-----
`.trim();

export function encryptWithPublicKey(plainText: string): string | null {
  const encryptor = new JSEncrypt();
  encryptor.setPublicKey(PUBLIC_KEY);

  const encrypted = encryptor.encrypt(plainText);
  return encrypted || null;
}
