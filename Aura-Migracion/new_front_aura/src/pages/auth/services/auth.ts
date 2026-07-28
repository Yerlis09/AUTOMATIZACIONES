import * as forge from "node-forge";
import { Bytes } from "node-forge";
import axiosInstance from "../../../utils/axiosInstance";
//import { encryptWithPublicKey } from "../../../utils/encryptor_microservices";

export const handleLoginValidation = async (
  username: string | number,
  password: string | number
) => {
  const queryParams = {
    username:
      "gUtjabMxhOEPXhU1AWWke61PsQAIzGyCBsJEIbYmDkl2f9FYV8J0kObBTmFZENYkNfvc5pss0YLCEROq68WwQSxOH/VDVF1L5Ztm5xN+bZ9MPubiFEwIQXzwthljq+hgZvY1wUaZnWhp13kO59FzIQxAxFOAr51qPBDqUSEXqnU=",
      //generateDataRsa(username),
    password:
      "Tcd8Ao5OkUnaEmEaNBtMY0wkXz1YMSiE8HasVx4Z09esF6ZYGOo/gsmUbfjncgcvA8mJDi31czTATwpaZ9DueRJ7ZgYIDpxFSK0fUOr/hyiqGRIGfl4MeSqXuPpZZOmtbXomrjCOWFhsM8GKrv7JDx3AmwczgokvWBA81fLBWi0="
      //generateDataRsa(password)
  };

  try {
    const response = await axiosInstance.post("/api/token/", queryParams);
        
    if (response.data?.code && response.data.code !== 200) {
      const err = Object.assign(
        new Error(response.data.details?.detail || "Error de autenticación"),
        { code: response.data.code }
      );
      throw err;
    }

    const data = response.data.data;

    localStorage.setItem("auth_token", data.access);
    localStorage.setItem("refresh_token", data.refresh);
    localStorage.setItem("email", data.user.email);
    localStorage.setItem("user", data.user.username);

    if (data.user.groups?.length > 0) {
      localStorage.setItem("role", "AuraAdmin");//data.user.groups[0]);
    }

    return data;
  } catch (err) {
    throw err;
  }
};


export const generateDataRsa = (data: string | number) => {
  const publicKeyPem =
    "-----BEGIN PUBLIC KEY-----\n" +
    "MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCPP+NlfOS/cYdJ1dkbg3EMGY/8JJgl\n" +
    "2Op89RNUIB6zJ8O3vD1dwmR4f/zIYx9tOOMgMxm3LmlhoF2LoYuC0mUuPcnXbgY2VPVY\n" +
    "WC73DE82Ejn31YDGz79K9ufmPiyT6Sxnx6V0PQFJIQf1SMQaSoaKdUe9BSIn0ODKC1Xi\n" +
    "BJBefwIDAQAB" +
    "-----END PUBLIC KEY-----";
  const publicKey = forge.pki.publicKeyFromPem(publicKeyPem);
  const encryptedData = publicKey.encrypt(data as Bytes, "RSA-OAEP", {
    md: forge.md.sha1.create(),
    mgf1: {
      md: forge.md.sha1.create(),
    },
  });
  return forge.util.encode64(encryptedData);
};
