module.exports = {
  "*.{js,jsx,ts,tsx}": ["yarn eslint --max-warnings=0 --fix", "prettier --write"],
  "*.{json,css,scss,md}": ["prettier --write"],
};
