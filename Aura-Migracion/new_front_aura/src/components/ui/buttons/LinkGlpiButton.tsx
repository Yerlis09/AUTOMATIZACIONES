import { useState } from 'react';
import { Tooltip } from '@mui/material';
import LinkIcon from "@mui/icons-material/Link";

export const LinkGlpi = ({link}) => {  
  const [validAtob, setValidAtob] = useState(false)

  function isValidBase64String() {
    try {
      return atob(link);
    } catch (error) {      
      setValidAtob(true)
    }
  }

  const getLinkToConsult = (): string => {
    if (!link) return;
    const validateEncryption = /^(http:\/\/|https:\/\/)/i;
    if (validateEncryption.test(link)) return link

    isValidBase64String()
  }  

  if (validAtob) return null;
  
  return (
    <>
      {link && (
        <a
          href={getLinkToConsult()}
          target="_blank"
          rel="noopener noreferrer"
          className="text-gray-400 hover:text-brand-300 cursor-pointer"
        >
          <Tooltip title="Ingresar al link GLPI" placement="top" arrow>
            <LinkIcon />
          </Tooltip>
        </a>
      )}
    </>
  );
};
export default LinkGlpi;
