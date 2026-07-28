import { useState } from 'react';
import { toast } from 'react-toastify';
import axios from 'axios';

import Spinner from '../spinner/Spinner';
import TooltipIconButton from './TooltipIconButton';

export const PdfButton = ({ estimate }) => {
  const [isLoadingPdf, setIsLoadingPdf] = useState({
    id: null,
    status: false,
  });

  const handleGeneratePdf = () => {
    setIsLoadingPdf({
      id: estimate?.id,
      status: true,
    });
    axios
      .post(
        "/api/utilities/generateAndSavePdf",
        {},
        { params: { id: estimate.id } }
      )
      .then((res) => {
        downloadPdf(res?.data?.file);
      })
      .catch(() => {
        setIsLoadingPdf({ id: null, status: false });
        toast.error("Error al generar el archivo PDF");
      });
  };

  const downloadPdf = (fileName: string) => {
    axios
      .post(`/api/utilities/download/${fileName}`, {}, { params: {} })
      .then((res) => {
        handleDownloadPdfByte(res?.data, fileName, "pdf");
      })
      .catch(() => {
        setIsLoadingPdf({ id: null, status: false });
        toast.error("Error al generar el archivo PDF");
      });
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
    setIsLoadingPdf({ id: null, status: false });
  };

  return (
    <>
      {isLoadingPdf.status && isLoadingPdf.id === estimate.id ? (
        <Spinner type="button" />
      ) : (
        <TooltipIconButton
          icon="pdf"
          tooltipText="Descargar documento PDF"
          action={handleGeneratePdf}
        />
      )}
    </>
  );
};
