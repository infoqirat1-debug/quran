import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import React from "react";
import { Platform, StyleSheet, View } from "react-native";

// NOTE: Orientation is controlled via app.json infoPlist settings
// Do NOT use runtime orientation locking as it causes iPad launch crashes
// The app.json already specifies landscape-only for both iPhone and iPad

export default function RootLayout() {
  // For web, wrap in a landscape container
  if (Platform.OS === 'web') {
    return (
      <View style={styles.webLandscapeContainer}>
        <View style={styles.webLandscapeContent}>
          <StatusBar hidden />
          <Stack
            screenOptions={{
              headerShown: false,
              animation: "fade",
            }}
          >
            <Stack.Screen name="index" />
          </Stack>
        </View>
      </View>
    );
  }

  return (
    <>
      <StatusBar hidden />
      <Stack
        screenOptions={{
          headerShown: false,
          animation: "fade",
        }}
      >
        <Stack.Screen name="index" />
      </Stack>
    </>
  );
}

const styles = StyleSheet.create({
  webLandscapeContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#fff',
  },
  webLandscapeContent: {
    width: '100vw' as any,
    height: '100vh' as any,
    maxWidth: 1200,
    maxHeight: 700,
    aspectRatio: 16 / 9,
  },
});
