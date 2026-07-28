import { useState } from 'react';
import { toast } from 'react-toastify';

/* Utils */
import { postDataWithParams } from '../../../utils/getDataAxios';

/* Components */
import Spinner from '../spinner/Spinner';
import TooltipIconButton from './TooltipIconButton';

/* Hooks */
import useRole from '../../../hooks/useRole';

/* Types */
import { ROLES } from '../../../types/loginTypes';

//TODO: Organizar la funcionalidad
export const DownloadFileButton = (props) => {
  const { estimate } = props; 
  const { role } = useRole();

  const [isLoadingDownload, setIsLoadingDownload] = useState({
    id: null,
    status: false,
  });

  const handleDownloadFile = (id: string) => {
    setIsLoadingDownload({ id, status: true });
    postDataWithParams(`/api/utilities/downloadAnyFileById/${id}`, {}, {})
      .then((res: any) => {
        handleDownloadPdfByte(res?.base64, null, "any", res?.fileExtension);
      })
      .catch(() => {
        toast.error("No se pudo descargar el archivo del estimado");
      })
      .finally(() => setIsLoadingDownload({ id: null, status: false }));
  };

  const handleDownloadPdfByte = (
    blob: any,
    fileName: string,
    type: string,
    extension: string = null
  ) => {
    const binaryData: any = atob(blob);
    const binaryLen = binaryData.length;
    const bytes = new Uint8Array(binaryLen);
    for (let i = 0; i < binaryLen; i++) {
      const ascii = binaryData.charCodeAt(i);
      bytes[i] = ascii;
    }
    const blobPdf = new Blob([bytes], { type: "application/octet-stream" });
    const blobUrl = URL.createObjectURL(blobPdf);
    const a = document.createElement("a");
    a.href = blobUrl;
    a.download =
      type === "pdf" ? `${fileName}.pdf` : `estimateFile.${extension}`;
    a.click();
    URL.revokeObjectURL(blobUrl);
  };

  if (role !== ROLES.AuraUser) return null;

  return (
    <>
      {
        isLoadingDownload.status && isLoadingDownload.id === estimate.id ? (
          <Spinner type="button" />
        ) : (
          <TooltipIconButton
            icon="download"
            tooltipText="Descargar archivo"
            action={() => handleDownloadFile(estimate.id)}
          />
        )}
    </>
  );
};

/* {role.role === ROLES.cloud &&
  (isLoadingDownload.status && isLoadingDownload.id === estimate.id ? (
    <Spinner type="button" />
  ) : (
    <TooltipIconButton
      icon="download"
      tooltipText="Descargar archivo"
      action={() => handleDownloadFile(estimate.id)}
    />
  ))} */
