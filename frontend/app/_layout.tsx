import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import * as ScreenOrientation from "expo-screen-orientation";
import { useEffect } from "react";
import React from "react";
import { Platform } from "react-native";

export default function RootLayout() {
  useEffect(() => {
    // Lock to landscape mode (with error handling for unsupported environments)
    const lockOrientation = async () => {
      try {
        // Only try to lock orientation on native platforms
        if (Platform.OS !== 'web') {
          await ScreenOrientation.lockAsync(ScreenOrientation.OrientationLock.LANDSCAPE);
        }
      } catch (error) {
        // Silently fail if orientation lock is not supported
        console.log("Screen orientation lock not supported:", error);
      }
    };
    lockOrientation();
  }, []);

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
