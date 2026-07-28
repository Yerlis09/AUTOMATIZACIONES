import { create, StateCreator } from "zustand";
interface ResourcesFormState {
  cellId: string;
  teamId: string;
  projectName: string;
  userName: string;
  email: string;
  linkGLPI: string;
  selectExistingProject: string;
}

interface Actions {
  updateCell: (cell: string) => void;
  updateCellAndTeam: (cell: string, team: string) => void;
  updateUserName: (value: string) => void;
  updateEmail: (value: string) => void;
  updateLinkGLPI: (value: string) => void;
  updateProjectName: (value: string) => void;
  updateSelectedProject: (value: string) => void;
  setDataOnUpdate: (data: any) => void;
  resetCellAndProject: () => void;
  reset: () => void;
}

const initialState: ResourcesFormState = {
  cellId: "",
  teamId: "",
  projectName: "",
  userName: "",
  email: "",
  linkGLPI: "",
  selectExistingProject: "",
};

const storeApi: StateCreator<ResourcesFormState & Actions> = (set) => ({
  ...initialState,

  updateCell: (cell: string) => set({ cellId: cell }),
  updateCellAndTeam: (cell: string, team: string) => set({ cellId: cell, teamId: team }),
  updateUserName: (value: string) => set({ userName: value }),
  updateEmail: (value: string) => set({ email: value }),
  updateLinkGLPI: (value: string) => set({ linkGLPI: value }),
  updateProjectName: (value: string) => set({ projectName: value }),
  updateSelectedProject: (value: string) => set({ selectExistingProject: value }),
  setDataOnUpdate: (data: any) =>
    set({
      cellId: data.cellId,
      teamId: data.teamId,
      projectName: data.projectName,
      userName: data.userName,
      email: data.email,
      linkGLPI: data.linkGLPI,
    }),
  resetCellAndProject: () => set({ cellId: "", selectExistingProject: "", teamId: "" }),
  reset: () => set(initialState),
});

export const useResourcesFormStore = create<ResourcesFormState & Actions>()(storeApi);
