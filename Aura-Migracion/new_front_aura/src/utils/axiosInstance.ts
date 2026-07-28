import axios from "axios";
 
const axiosInstance = axios.create({
  baseURL: "https://aura-test.telefonicawebsites.co:50000/bff",
  headers: {
    "Content-Type": "application/json",
  },
});
 
export default axiosInstance;