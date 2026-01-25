import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import * as ScreenOrientation from "expo-screen-orientation";
import { useEffect } from "react";
import React from "react";
import { Platform, StyleSheet, View } from "react-native";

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
