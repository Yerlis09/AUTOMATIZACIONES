import axios from "axios";

export function postDataWithParams(url, data = {}, params = {}) {
  return new Promise((resolve, reject) => {
    axios
      .post(url, data, { params: params })
      .then((response) => {
        if (response.status === 200) {
          resolve(response.data);
        } else {
          reject(new Error("Error el solicitar los datos de la API"));
        }
      })
      .catch((error) => {
        reject(error);
      });
  });
}
