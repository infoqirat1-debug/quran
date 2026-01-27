import React, { useEffect, useState, useCallback, useRef } from "react";
import {
  View,
  Text,
  StyleSheet,
  Image,
  TouchableOpacity,
  ActivityIndicator,
  Dimensions,
  FlatList,
  Modal,
  Alert,
  Platform,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { SURAH_INDEX, JUZ_INDEX, TOTAL_PAGES } from "../data/quranData";

const { width: SCREEN_WIDTH, height: SCREEN_HEIGHT } = Dimensions.get("window");

// Types
interface Surah {
  number: number;
  name: string;
  arabic: string;
  verses: number;
  page: number;
  juz: number;
}

interface Juz {
  number: number;
  name: string;
  arabic: string;
  page: number;
}

interface Bookmark {
  id: string;
  page: number;
  label: string;
  created_at: string;
}

// Import all page images statically for offline use
// This creates a mapping from page number to local image asset
const pageImages: { [key: number]: any } = {};
for (let i = 1; i <= TOTAL_PAGES; i++) {
  pageImages[i] = { uri: `asset:/quran_pages/page_${i}.jpg` };
}

// Helper function to get page image source
const getPageImage = (pageNum: number) => {
  // For React Native, we need to use require for bundled assets
  // But since we have 850 images, we'll use a different approach
  return { uri: `asset:/quran_pages/page_${pageNum}.jpg` };
};

export default function QuranReader() {
  // State
  const [currentPage, setCurrentPage] = useState(3); // Start from page 3 (Al-Fatihah)
  const [totalPages] = useState(TOTAL_PAGES);
  const [loading, setLoading] = useState(false);
  const [surahs] = useState<Surah[]>(SURAH_INDEX);
  const [juzList] = useState<Juz[]>(JUZ_INDEX);
  const [bookmarks, setBookmarks] = useState<Bookmark[]>([]);
  const [showNavModal, setShowNavModal] = useState(false);
  const [navTab, setNavTab] = useState<"surah" | "juz" | "bookmark">("surah");
  const [showControls, setShowControls] = useState(true);
  const [isPageBookmarked, setIsPageBookmarked] = useState(false);
  const [firstLoad, setFirstLoad] = useState(true);
  
  const controlsTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  // Load initial data
  useEffect(() => {
    loadInitialData();
  }, []);

  // Check if current page is bookmarked
  useEffect(() => {
    const bookmarked = bookmarks.some(
      (b) => b.page === currentPage || b.page === currentPage + 1
    );
    setIsPageBookmarked(bookmarked);
  }, [currentPage, bookmarks]);

  // Auto-hide controls after some time (but not on first load)
  useEffect(() => {
    if (showControls && !firstLoad) {
      if (controlsTimeoutRef.current) {
        clearTimeout(controlsTimeoutRef.current);
      }
      controlsTimeoutRef.current = setTimeout(() => {
        setShowControls(false);
      }, 8000); // 8 seconds
    }
    return () => {
      if (controlsTimeoutRef.current) {
        clearTimeout(controlsTimeoutRef.current);
      }
    };
  }, [showControls, firstLoad]);
  
  // Set firstLoad to false after a delay
  useEffect(() => {
    const timer = setTimeout(() => {
      setFirstLoad(false);
    }, 10000); // After 10 seconds, allow auto-hide
    return () => clearTimeout(timer);
  }, []);

  const loadInitialData = async () => {
    try {
      // Load saved progress
      const savedPage = await AsyncStorage.getItem("currentPage");
      if (savedPage) {
        const pageNum = parseInt(savedPage);
        // Ensure we start on an odd page for dual view
        const startPage = pageNum % 2 === 0 ? pageNum - 1 : pageNum;
        setCurrentPage(Math.max(1, startPage));
      }

      // Load bookmarks from local storage
      await loadBookmarks();
    } catch (error) {
      console.error("Error loading initial data:", error);
    }
  };

  const loadBookmarks = async () => {
    try {
      const stored = await AsyncStorage.getItem("bookmarks");
      if (stored) {
        setBookmarks(JSON.parse(stored));
      }
    } catch (error) {
      console.error("Error loading bookmarks:", error);
    }
  };

  const saveBookmarks = async (newBookmarks: Bookmark[]) => {
    try {
      await AsyncStorage.setItem("bookmarks", JSON.stringify(newBookmarks));
      setBookmarks(newBookmarks);
    } catch (error) {
      console.error("Error saving bookmarks:", error);
    }
  };

  // Navigation functions
  const goToNextPage = async () => {
    if (currentPage + 2 <= totalPages) {
      const newPage = currentPage + 2;
      setCurrentPage(newPage);
      await AsyncStorage.setItem("currentPage", newPage.toString());
    }
  };

  const goToPreviousPage = async () => {
    if (currentPage - 2 >= 1) {
      const newPage = currentPage - 2;
      setCurrentPage(newPage);
      await AsyncStorage.setItem("currentPage", newPage.toString());
    }
  };

  const goToPage = async (page: number) => {
    // Go directly to the requested page
    const targetPage = page % 2 === 0 ? page - 1 : page;
    const newPage = Math.max(1, targetPage);
    console.log(`Going to page ${page}, adjusted to ${newPage}`);
    setCurrentPage(newPage);
    await AsyncStorage.setItem("currentPage", newPage.toString());
    setShowNavModal(false);
  };

  // Bookmark functions
  const toggleBookmark = async () => {
    const existingIndex = bookmarks.findIndex(
      (b) => b.page === currentPage || b.page === currentPage + 1
    );

    if (existingIndex >= 0) {
      // Remove bookmark
      const newBookmarks = bookmarks.filter((_, i) => i !== existingIndex);
      await saveBookmarks(newBookmarks);
    } else {
      // Add bookmark
      const newBookmark: Bookmark = {
        id: Date.now().toString(),
        page: currentPage,
        label: `Page ${currentPage}-${currentPage + 1}`,
        created_at: new Date().toISOString(),
      };
      await saveBookmarks([newBookmark, ...bookmarks]);
    }
  };

  const deleteBookmark = async (id: string) => {
    const newBookmarks = bookmarks.filter((b) => b.id !== id);
    await saveBookmarks(newBookmarks);
  };

  const handleScreenTap = () => {
    setShowControls(!showControls);
  };

  // Find current Surah
  const getCurrentSurah = () => {
    for (let i = surahs.length - 1; i >= 0; i--) {
      if (surahs[i].page <= currentPage + 1) {
        return surahs[i];
      }
    }
    return surahs[0];
  };

  const currentSurah = getCurrentSurah();

  // Get image paths for current pages
  const rightPageNum = currentPage;
  const leftPageNum = currentPage + 1;

  // Render Surah list item
  const renderSurahItem = ({ item }: { item: Surah }) => (
    <TouchableOpacity
      style={styles.listItem}
      onPress={() => goToPage(item.page)}
    >
      <View style={styles.listItemNumber}>
        <Text style={styles.listItemNumberText}>{item.number}</Text>
      </View>
      <View style={styles.listItemContent}>
        <Text style={styles.listItemArabic}>{item.arabic}</Text>
        <Text style={styles.listItemName}>{item.name}</Text>
        <Text style={styles.listItemDetail}>
          {item.verses} Verses • Page {item.page} • Juz {item.juz}
        </Text>
      </View>
      <Ionicons name="chevron-forward" size={20} color="#666" />
    </TouchableOpacity>
  );

  // Render Juz list item
  const renderJuzItem = ({ item }: { item: Juz }) => (
    <TouchableOpacity
      style={styles.listItem}
      onPress={() => goToPage(item.page)}
    >
      <View style={styles.listItemNumber}>
        <Text style={styles.listItemNumberText}>{item.number}</Text>
      </View>
      <View style={styles.listItemContent}>
        <Text style={styles.listItemArabic}>{item.arabic}</Text>
        <Text style={styles.listItemName}>{item.name}</Text>
        <Text style={styles.listItemDetail}>Page {item.page}</Text>
      </View>
      <Ionicons name="chevron-forward" size={20} color="#666" />
    </TouchableOpacity>
  );

  // Render Bookmark list item
  const renderBookmarkItem = ({ item }: { item: Bookmark }) => (
    <TouchableOpacity
      style={styles.listItem}
      onPress={() => goToPage(item.page)}
    >
      <View style={[styles.listItemNumber, { backgroundColor: "#D4AF37" }]}>
        <Ionicons name="bookmark" size={18} color="#fff" />
      </View>
      <View style={styles.listItemContent}>
        <Text style={styles.listItemName}>{item.label || `Page ${item.page}`}</Text>
        <Text style={styles.listItemDetail}>Page {item.page}</Text>
      </View>
      <TouchableOpacity
        onPress={() => deleteBookmark(item.id)}
        style={styles.deleteButton}
      >
        <Ionicons name="trash-outline" size={20} color="#ff4444" />
      </TouchableOpacity>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      {/* Main Reading Area */}
      <TouchableOpacity
        style={styles.readingArea}
        activeOpacity={1}
        onPress={handleScreenTap}
      >
        {loading ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#D4AF37" />
            <Text style={styles.loadingText}>Loading pages...</Text>
          </View>
        ) : (
          <View style={styles.dualPageContainer}>
            {/* Left Page (next page in reading order) */}
            <View style={styles.pageContainer}>
              {leftPageNum <= totalPages ? (
                <Image
                  source={require(`../assets/quran_pages/page_${leftPageNum}.jpg`)}
                  style={styles.pageImage}
                  resizeMode="stretch"
                  defaultSource={require('../assets/quran_pages/page_3.jpg')}
                />
              ) : (
                <View style={styles.emptyPage}>
                  <Text style={styles.emptyPageText}>End of Quran</Text>
                </View>
              )}
            </View>

            {/* Right Page (current page in reading order) */}
            <View style={styles.pageContainer}>
              <Image
                source={require(`../assets/quran_pages/page_${rightPageNum}.jpg`)}
                style={styles.pageImage}
                resizeMode="stretch"
                defaultSource={require('../assets/quran_pages/page_3.jpg')}
              />
            </View>
          </View>
        )}
      </TouchableOpacity>

      {/* Controls Overlay */}
      {showControls && (
        <View style={styles.controlsOverlay}>
          {/* Top Bar */}
          <View style={styles.topBar}>
            <TouchableOpacity
              style={styles.navButton}
              onPress={() => setShowNavModal(true)}
            >
              <Ionicons name="menu" size={24} color="#fff" />
            </TouchableOpacity>

            <View style={styles.titleContainer}>
              {currentSurah && (
                <>
                  <Text style={styles.surahName}>{currentSurah.arabic}</Text>
                  <Text style={styles.surahNameEnglish}>
                    {currentSurah.name}
                  </Text>
                </>
              )}
            </View>

            <TouchableOpacity
              style={styles.navButton}
              onPress={toggleBookmark}
            >
              <Ionicons
                name={isPageBookmarked ? "bookmark" : "bookmark-outline"}
                size={24}
                color={isPageBookmarked ? "#D4AF37" : "#fff"}
              />
            </TouchableOpacity>
          </View>

          {/* Bottom Bar - Arabic style navigation */}
          <View style={styles.bottomBar}>
            {/* LEFT button (← arrow) - Goes to NEXT pages (higher numbers) */}
            <TouchableOpacity
              style={[
                styles.pageNavButton,
                currentPage + 2 > totalPages && styles.pageNavButtonDisabled,
              ]}
              onPress={goToNextPage}
              disabled={currentPage + 2 > totalPages}
            >
              <Ionicons
                name="chevron-back"
                size={28}
                color={currentPage + 2 > totalPages ? "#666" : "#fff"}
              />
            </TouchableOpacity>

            {/* Page Info */}
            <View style={styles.pageInfo}>
              <Text style={styles.pageNumber}>
                {currentPage} - {Math.min(currentPage + 1, totalPages)}
              </Text>
              <Text style={styles.totalPages}>of {totalPages}</Text>
            </View>

            {/* RIGHT button (→ arrow) - Goes to PREVIOUS pages (lower numbers) */}
            <TouchableOpacity
              style={[
                styles.pageNavButton,
                currentPage <= 1 && styles.pageNavButtonDisabled,
              ]}
              onPress={goToPreviousPage}
              disabled={currentPage <= 1}
            >
              <Ionicons
                name="chevron-forward"
                size={28}
                color={currentPage <= 1 ? "#666" : "#fff"}
              />
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* Navigation Modal - Landscape optimized */}
      <Modal
        visible={showNavModal}
        animationType="fade"
        transparent={true}
        onRequestClose={() => setShowNavModal(false)}
        supportedOrientations={['landscape', 'landscape-left', 'landscape-right']}
      >
        <View style={styles.modalContainer}>
          <View style={styles.modalContent}>
            {/* Modal Header */}
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Navigation</Text>
              <TouchableOpacity
                onPress={() => setShowNavModal(false)}
                style={styles.closeButton}
              >
                <Ionicons name="close" size={28} color="#333" />
              </TouchableOpacity>
            </View>

            {/* Tabs */}
            <View style={styles.tabContainer}>
              <TouchableOpacity
                style={[styles.tab, navTab === "surah" && styles.activeTab]}
                onPress={() => setNavTab("surah")}
              >
                <Text
                  style={[
                    styles.tabText,
                    navTab === "surah" && styles.activeTabText,
                  ]}
                >
                  Surah
                </Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.tab, navTab === "juz" && styles.activeTab]}
                onPress={() => setNavTab("juz")}
              >
                <Text
                  style={[
                    styles.tabText,
                    navTab === "juz" && styles.activeTabText,
                  ]}
                >
                  Juz
                </Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.tab, navTab === "bookmark" && styles.activeTab]}
                onPress={() => setNavTab("bookmark")}
              >
                <Text
                  style={[
                    styles.tabText,
                    navTab === "bookmark" && styles.activeTabText,
                  ]}
                >
                  Bookmarks
                </Text>
              </TouchableOpacity>
            </View>

            {/* List Content */}
            <View style={styles.listContainer}>
              {navTab === "surah" && surahs.length > 0 && (
                <FlatList
                  data={surahs}
                  renderItem={renderSurahItem}
                  keyExtractor={(item) => item.number.toString()}
                  showsVerticalScrollIndicator={true}
                  initialNumToRender={20}
                />
              )}
              {navTab === "juz" && juzList.length > 0 && (
                <FlatList
                  data={juzList}
                  renderItem={renderJuzItem}
                  keyExtractor={(item) => item.number.toString()}
                  showsVerticalScrollIndicator={true}
                  initialNumToRender={15}
                />
              )}
              {navTab === "bookmark" && (
                <>
                  {bookmarks.length === 0 ? (
                    <View style={styles.emptyBookmarks}>
                      <Ionicons
                        name="bookmark-outline"
                        size={48}
                        color="#999"
                      />
                      <Text style={styles.emptyBookmarksText}>
                        No bookmarks yet
                      </Text>
                      <Text style={styles.emptyBookmarksSubtext}>
                        Tap the bookmark icon while reading to add one
                      </Text>
                    </View>
                  ) : (
                    <FlatList
                      data={bookmarks}
                      renderItem={renderBookmarkItem}
                      keyExtractor={(item) => item.id}
                      showsVerticalScrollIndicator={true}
                    />
                  )}
                </>
              )}
            </View>
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#fff",
    padding: 0,
    margin: 0,
  },
  readingArea: {
    flex: 1,
    padding: 0,
    margin: 0,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  loadingText: {
    color: "#fff",
    marginTop: 12,
    fontSize: 16,
  },
  dualPageContainer: {
    flex: 1,
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "stretch",
    backgroundColor: "#fff",
    paddingHorizontal: 60,
    marginLeft: 60,
    marginRight: 60,
  },
  pageContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  pageImage: {
    flex: 1,
    width: "100%",
    height: "100%",
  },
  pageDivider: {
    width: 0,
  },
  emptyPage: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#1a1a1a",
  },
  emptyPageText: {
    fontSize: 18,
    color: "#666",
  },
  controlsOverlay: {
    ...StyleSheet.absoluteFillObject,
    justifyContent: "space-between",
    pointerEvents: "box-none",
  },
  topBar: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: "rgba(0,0,0,0.7)",
  },
  navButton: {
    padding: 8,
  },
  titleContainer: {
    alignItems: "center",
  },
  surahName: {
    color: "#D4AF37",
    fontSize: 22,
    fontWeight: "bold",
  },
  surahNameEnglish: {
    color: "#fff",
    fontSize: 14,
  },
  bottomBar: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 24,
    paddingVertical: 12,
    backgroundColor: "rgba(0,0,0,0.7)",
  },
  pageNavButton: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: "rgba(212,175,55,0.3)",
    justifyContent: "center",
    alignItems: "center",
  },
  pageNavButtonDisabled: {
    backgroundColor: "rgba(100,100,100,0.3)",
  },
  pageInfo: {
    alignItems: "center",
  },
  pageNumber: {
    color: "#D4AF37",
    fontSize: 20,
    fontWeight: "bold",
  },
  totalPages: {
    color: "#999",
    fontSize: 14,
  },
  // Modal styles - Landscape optimized
  modalContainer: {
    flex: 1,
    backgroundColor: "rgba(0,0,0,0.5)",
    justifyContent: "center",
    alignItems: "center",
    flexDirection: "row",
  },
  modalContent: {
    width: "60%",
    height: "90%",
    backgroundColor: "#fff",
    borderRadius: 16,
    overflow: "hidden",
  },
  modalHeader: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 20,
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: "#eee",
  },
  modalTitle: {
    fontSize: 22,
    fontWeight: "bold",
    color: "#333",
  },
  closeButton: {
    padding: 4,
  },
  tabContainer: {
    flexDirection: "row",
    borderBottomWidth: 1,
    borderBottomColor: "#eee",
  },
  tab: {
    flex: 1,
    paddingVertical: 14,
    alignItems: "center",
  },
  activeTab: {
    borderBottomWidth: 3,
    borderBottomColor: "#D4AF37",
  },
  tabText: {
    fontSize: 16,
    color: "#666",
  },
  activeTabText: {
    color: "#D4AF37",
    fontWeight: "bold",
  },
  listContainer: {
    flex: 1,
  },
  listItem: {
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: "#f0f0f0",
  },
  listItemNumber: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: "#1a5f3c",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 12,
  },
  listItemNumberText: {
    color: "#fff",
    fontSize: 14,
    fontWeight: "bold",
  },
  listItemContent: {
    flex: 1,
  },
  listItemArabic: {
    fontSize: 20,
    color: "#333",
    textAlign: "left",
  },
  listItemName: {
    fontSize: 16,
    color: "#333",
    fontWeight: "500",
  },
  listItemDetail: {
    fontSize: 12,
    color: "#999",
    marginTop: 2,
  },
  deleteButton: {
    padding: 8,
  },
  emptyBookmarks: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    padding: 40,
  },
  emptyBookmarksText: {
    fontSize: 18,
    color: "#666",
    marginTop: 16,
  },
  emptyBookmarksSubtext: {
    fontSize: 14,
    color: "#999",
    marginTop: 8,
    textAlign: "center",
  },
});
