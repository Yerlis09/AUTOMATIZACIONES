export const validateLinkGlpi = (value: string) => {
  const isValidUrl = /^https:\/\//.test(value);
  if (!isValidUrl) {
    return true;
  }
  return false;
};
