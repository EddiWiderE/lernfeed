import type { CapacitorConfig } from '@capacitor/cli';

// Android-Version: verpackt die gebaute Web-App (dist/) als native App.
const config: CapacitorConfig = {
  appId: 'de.eddiwider.lernfeed',
  appName: 'Lernfeed',
  webDir: 'dist',
  backgroundColor: '#0b0d10',
  android: { allowMixedContent: false },
};

export default config;
