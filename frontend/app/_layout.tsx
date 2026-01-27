import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import * as ScreenOrientation from "expo-screen-orientation";
import { useEffect } from "react";
import React from "react";
import { Platform, StyleSheet, View } from "react-native";

export default function RootLayout() {
  useEffect(() => {
    // Force landscape mode on app start and prevent any rotation
    const lockOrientation = async () => {
      try {
        if (Platform.OS !== 'web') {
          // First unlock to reset any previous state
          await ScreenOrientation.unlockAsync();
          // Then lock to landscape only
          await ScreenOrientation.lockAsync(
            ScreenOrientation.OrientationLock.LANDSCAPE
          );
        }
      } catch (error) {
        console.log("Screen orientation lock not supported:", error);
      }
    };
    
    lockOrientation();
    
    // Add listener to re-lock if orientation somehow changes
    const subscription = ScreenOrientation.addOrientationChangeListener(() => {
      lockOrientation();
    });
    
    return () => {
      ScreenOrientation.removeOrientationChangeListener(subscription);
    };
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
