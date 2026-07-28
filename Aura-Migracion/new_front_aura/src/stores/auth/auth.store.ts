import { create, StateCreator } from "zustand";
import jwt_decode from "jwt-decode";

interface DecodedToken {
  token_type?: string;
  exp: number;
  iat: number;
  jti: string;
  user_id: number;
  [key: string]: unknown;
}

interface State {
  user: DecodedToken | null;
  accessToken: string | null;
  refreshToken: string | null;
}

interface Actions {
  login: (data: { access: string; refresh: string }) => void;
  logout: () => void;
}

const initialState: State = {
  user: null,
  accessToken: null,
  refreshToken: null,
};

const storeApi: StateCreator<State & Actions> = (set) => ({
  ...initialState,

  login: ({ access, refresh }) => {
    if (!access || !refresh) {
      console.error("Tokens faltantes en login");
      set(initialState);
      return;
    }

    try {
      const decoded = jwt_decode<DecodedToken>(access);

      localStorage.setItem("auth_token", access);
      localStorage.setItem("refresh_token", refresh);
      localStorage.setItem("user_id", String(decoded.user_id));
      localStorage.setItem("token_exp", String(decoded.exp));

      set({
        user: decoded,
        accessToken: access,
        refreshToken: refresh,
      });
    } catch (error) {
      console.error("Error decoding token:", error);
      set(initialState);
    }
  },

  logout: () => {
    localStorage.removeItem("auth_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user_id");
    localStorage.removeItem("token_exp");
    set(initialState);
  },
});

export const useAuthStore = create<State & Actions>()(storeApi);
