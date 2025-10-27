//import { useTheme } from './ThemeContext';
import { catppuccin } from "./Theme";
import { useColorScheme } from 'react-native';

export const addAlphaToHex = (hex, alpha = 1) => {
  // Ensure hex starts with #
  hex = hex.replace('#', '');

  // Clamp alpha between 0 and 1, then convert to 2-digit hex
  const alphaHex = Math.round(alpha * 255).toString(16).padStart(2, '0');

  return `#${hex}${alphaHex}`;
};

export default function BlendedColors() {
  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;
  const themeGradients = {
    rosewaterFlamingo: [theme.rosewater, theme.flamingo],
    flamingoPink: [theme.flamingo, theme.pink],
    pinkMauve: [theme.pink, theme.mauve],
    mauveRed: [theme.mauve, theme.red],
    redMaroon: [theme.red, theme.maroon],
    maroonPeach: [theme.maroon, theme.peach],
    peachYellow: [theme.peach, theme.yellow],
    yellowGreen: [theme.yellow, theme.green],
    greenTeal: [theme.green, theme.teal],
    tealSky: [theme.teal, theme.sky],
    skySapphire: [theme.sky, theme.sapphire],
    sapphireBlue: [theme.sapphire, theme.blue],
    blueLavender: [theme.blue, theme.lavender],
  };
  return { themeGradients };
}
