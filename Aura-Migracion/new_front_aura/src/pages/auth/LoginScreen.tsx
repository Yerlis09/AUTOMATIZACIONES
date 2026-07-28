//import axios from "axios";
import { toast } from "react-toastify";
import { /*useEffect,*/ useState } from "react";
import { Alert } from "@mui/material";
import { useNavigate } from "react-router-dom";

/* Icons */
import PersonIcon from "@mui/icons-material/Person";
import LockIcon from "@mui/icons-material/Lock";
// import SmartToyIcon from "@mui/icons-material/SmartToy";

/* Assets */
// import captchaIcon from "../../assets/picCAPTCHA.png";
import telefonicaLogo from "../../assets/logo512.png";
import telefonicaImgFooter from "../../assets/telefonica-logo-blue.png";

/* Components */
import Spinner from "../../components/ui/spinner/Spinner";
import FirstIconInput from "../../components/ui/inputs/FirstIconInput";

/* Custom Hooks */
import useInput from "../../hooks/useInput";
import { useAuthStore } from '../../stores';

/* Services */
import { handleLoginValidation } from "./services/auth";

/* Types */
// import { Captcha } from "../../types/loginTypes";

const LoginScreen = () => {
  // Estado del captcha (comentado porque el microservicio no existe aún)
  /*
  const [captchaData, setCaptchaData] = useState<Captcha>({
    data: null,
    loading: false,
  });
  */

  const [authErrors, setAuthErrors] = useState({
    show: false,
    message: null,
  });
  const [loadingAuth, setLoadingAuth] = useState(false);
  const login = useAuthStore((state) => state.login);

  const userInput = useInput("");
  const passwordInput = useInput("");
  // const captchaInput = useInput("");

  const navigate = useNavigate();

  // useEffect(() => {
  //   getCaptcha();
  // }, []);

  // Función para obtener el captcha (comentada)
  /*
  const getCaptcha = () => {
    setCaptchaData({ ...captchaData, loading: true });
    axios
      .post("/api/captcha", {})
      .then((res) => {
        setCaptchaData((prevData) => ({
          ...prevData,
          data: res.data.values,
          loading: false,
        }));
      })
      .catch((err) => {
        console.error(err);
        toast.error("Error al generar captcha.");
        setCaptchaData((prevData) => ({
          ...prevData,
          loading: false,
        }));
      });
  };
  */

  const handleLogin = () => {
    if (!userInput.value || !passwordInput.value) {
      setAuthErrors({ show: true, message: "Llenar todos los campos." });
      return;
    }

    setLoadingAuth(true);
    handleLoginValidation(String(userInput.value), String(passwordInput.value))
    .then((res) => {
      const { access, refresh } = res; // aquí sí extraes desde la respuesta completa
      login({ access, refresh });
      navigate("/");
    })
      .catch((error) => {
        const errMsg = {
          show: true,
          message: error?.response?.data?.details?.detail || error?.message
        };
        toast.error(errMsg.message);
        setAuthErrors(errMsg);
      })
      .finally(() => setLoadingAuth(false));
  };

  return (
    <div className="grid grid-cols-3">
      <div className="col-span-2 flex items-center justify-center">
        <div className="p-10 bg-white shadow-lg rounded-lg">
          <h1 className="mb-2.5 text-4xl font-bold text-navy-700 text-brand-300">
            <span className="font-light mr-1">Portal</span> DYT
          </h1>
          <p className="mb-9 ml-1 text-base text-gray-300">
            A continuación ingrese sus Credenciales.
          </p>
          <div className="flex flex-col gap-6 mt-6">
            <FirstIconInput
              placeholder="Usuario de red"
              icon={<PersonIcon />}
              {...userInput}
            />
            <FirstIconInput
              placeholder="Contraseña"
              icon={<LockIcon />}
              type="password"
              {...passwordInput}
            />

            {/*
            --- Captcha UI (comentado) ---
            <div className="flex items-center justify-center gap-2 px-5">
              <div>
                <img
                  onClick={getCaptcha}
                  src={captchaIcon}
                  alt="Captcha Icon"
                  className="w-9 cursor-pointer"
                />
              </div>
              <div className="flex-1 flex justify-center">
                {captchaData?.loading ? (
                  <Spinner />
                ) : (
                  captchaData?.data?.Image && (
                    <img
                      src={`data:image/jpeg;base64,${captchaData?.data?.Image}`}
                      alt="Captcha"
                    />
                  )
                )}
              </div>
            </div>
            <FirstIconInput
              placeholder="Ingrese el código"
              icon={<SmartToyIcon />}
              {...captchaInput}
            />
            */}

            <button
              onClick={handleLogin}
              className="rounded-md py-2 my-4 bg-brand-300 font-bold text-white cursor-pointer"
            >
              {loadingAuth ? <Spinner type="button" /> : "Ingresar"}
            </button>

            {authErrors?.show && (
              <Alert severity="error">{authErrors?.message}</Alert>
            )}

            <div className="text-center mb-1">
              <div>
                <img
                  src={telefonicaImgFooter}
                  style={{ width: "140px", display: "inline" }}
                  height="10"
                  width="500"
                  alt="logo-footer"
                />
              </div>
              <div style={{ fontSize: "10px" }}>
                <label>
                  © 2023 Telefonica. Todos los derechos reservados.
                </label>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-brand-300 h-screen rounded-bl-[200px] flex items-center justify-center">
        <img src={telefonicaLogo} alt="Movistar Icon" className="w-72 h-72" />
      </div>
    </div>
  );
};

export default LoginScreen;
