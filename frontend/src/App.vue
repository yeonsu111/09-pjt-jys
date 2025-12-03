<template>
  <div class="app">
    <!-- 상단 바 -->
    <header class="topbar">
      <div class="brand">SSAFY 뉴스 검색기</div>

      <input
        class="search"
        v-model="query"
        placeholder="검색어를 입력하세요 (예: 인공지능, 금융, SSAFY)"
        @keyup.enter="fetchByQuery"
      />
      <button class="btn primary" @click="fetchByQuery">가져오기</button>

      <!-- ✅ F05: 모드 전환 버튼(활성화 색 구분) -->
      <button class="btn" :class="{ active: mode === 'all' }" @click="setMode('all')">
        전체 보기
      </button>
      <button
        class="btn"
        :class="{ active: mode === 'bookmarks' }"
        @click="setMode('bookmarks')"
      >
        북마크 보기
      </button>
    </header>

    <!-- 본문 -->
    <main class="main">
      <!-- 왼쪽: 뉴스 목록 -->
      <section class="list">
        <div v-if="loading" class="hint">불러오는 중...</div>
        <div v-else-if="news.length === 0" class="hint">
          {{ mode === "bookmarks" ? "북마크된 기사가 없습니다." : "아직 저장된 기사가 없습니다." }}
        </div>

        <ul v-else class="items">
          <li
            v-for="n in news"
            :key="n.id"
            class="item"
            :class="{ active: selected?.id === n.id }"
            @click="selectNews(n.id)"
          >
            <div class="row">
              <div class="title">{{ n.title }}</div>

              <!-- ✅ F04: 북마크 토글 -->
              <button
                class="star"
                :class="{ on: n.bookmarked }"
                @click.stop="toggleBookmark(n.id)"
                aria-label="bookmark"
                title="북마크"
              >
                ★
              </button>
            </div>

            <div class="meta">{{ n.pub_date }}</div>
          </li>
        </ul>
      </section>

      <!-- 오른쪽: 상세 -->
      <section class="detail">
        <div v-if="detailLoading" class="detailHint">상세 불러오는 중...</div>

        <div v-else-if="!selected" class="detailHint">
          왼쪽에서 기사를 선택하면 내용이 여기에 표시됩니다.
        </div>

        <!-- ✅ F03: 오른쪽 독립 스크롤 -->
        <div v-else class="detailCard">
          <h2 class="detailTitle">{{ selected.title }}</h2>
          <p class="detailDesc">{{ selected.description }}</p>
          <div class="detailMeta">발행일: {{ selected.pub_date }}</div>
          <a class="detailLink" :href="selected.link" target="_blank" rel="noreferrer">
            원문 링크
          </a>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import axios from "axios";

const API_BASE = "http://127.0.0.1:8000"; // 백엔드 주소

const news = ref([]);
const selected = ref(null);
const query = ref("");
const loading = ref(false);
const detailLoading = ref(false);

// ✅ F05: 전체/북마크 모드
const mode = ref("all"); // "all" | "bookmarks"

async function fetchAll() {
  loading.value = true;
  selected.value = null;
  try {
    const res = await axios.get(`${API_BASE}/api/news/`);
    news.value = res.data;
  } finally {
    loading.value = false;
  }
}

async function fetchBookmarks() {
  loading.value = true;
  selected.value = null;
  try {
    const res = await axios.get(`${API_BASE}/api/news/bookmarks/`); 
    news.value = res.data;
  } finally {
    loading.value = false;
  }
}

async function setMode(nextMode) {
  mode.value = nextMode;
  if (nextMode === "all") await fetchAll();
  else await fetchBookmarks();
}

async function fetchByQuery() {
  const q = query.value.trim();
  if (!q) return;

  loading.value = true;
  selected.value = null;
  try {
    // F01: 검색 + 저장
    await axios.get(`${API_BASE}/api/news/search/`, { params: { query: q } });

    // ✅ F05: 현재 모드 유지해서 다시 로딩
    if (mode.value === "all") await fetchAll();
    else await fetchBookmarks();
  } finally {
    loading.value = false;
  }
}

// ✅ F03: 제목 클릭 시 상세 API 호출
async function selectNews(id) {
  detailLoading.value = true;
  try {
    const res = await axios.get(`${API_BASE}/api/news/${id}/`);
    selected.value = res.data;
  } catch (e) {
    console.error(e);
  } finally {
    detailLoading.value = false;
  }
}

// ✅ F04 + F05: 북마크 토글(모드에 따라 리스트 유지/제거)
async function toggleBookmark(id) {
  const res = await axios.patch(`${API_BASE}/api/news/${id}/bookmark/`);

  // 상세 선택중이면 상세도 갱신
  if (selected.value && selected.value.id === id) {
    selected.value = res.data;
  }

  if (mode.value === "all") {
    // 전체보기: 해당 아이템만 갱신
    const idx = news.value.findIndex((x) => x.id === id);
    if (idx !== -1) news.value[idx] = res.data;
  } else {
    // 북마크보기: 해제되면 리스트에서 제거되어야 함
    if (res.data.bookmarked) {
      const idx = news.value.findIndex((x) => x.id === id);
      if (idx !== -1) news.value[idx] = res.data;
      else news.value.unshift(res.data);
    } else {
      news.value = news.value.filter((x) => x.id !== id);
      if (selected.value && selected.value.id === id) selected.value = null;
    }
  }
}

onMounted(() => {
  // ✅ F02: 페이지 접속 시 자동 호출 + F05 기본모드(all)
  setMode("all");
});
</script>

<style>
/* ✅ F02: 페이지 전체 스크롤 막기 */
html,
body {
  height: 100%;
  margin: 0;
  overflow: hidden;
  font-family: system-ui, -apple-system, Segoe UI, Roboto, "Noto Sans KR", sans-serif;
}

.app {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.topbar {
  height: 64px;
  display: flex;
  gap: 10px;
  align-items: center;
  padding: 0 16px;
  background: #1f5ed6;
  color: white;
}

.brand {
  font-weight: 700;
  min-width: 140px;
}

.search {
  flex: 1;
  height: 36px;
  padding: 0 12px;
  border-radius: 8px;
  border: none;
  outline: none;
}

.btn {
  height: 36px;
  padding: 0 12px;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  background: #ffffff;
}

.btn.primary {
  background: #f2c200;
}

/* ✅ F05: 활성 버튼 구분 */
.btn.active {
  font-weight: 800;
  outline: 2px solid rgba(255, 255, 255, 0.6);
}

.main {
  flex: 1;
  display: flex;
  gap: 12px;
  padding: 12px;
  background: #f3f5f7;
  min-height: 0; /* flex 내부 스크롤을 위해 필요 */
}

.list {
  width: 360px;
  background: white;
  border-radius: 12px;
  padding: 10px;
  min-height: 0;
  overflow-y: auto; /* ✅ 리스트 내부만 스크롤 */
}

.hint {
  color: #666;
  padding: 12px;
}

.items {
  list-style: none;
  padding: 0;
  margin: 0;
}

.item {
  padding: 10px;
  border-radius: 10px;
  margin-bottom: 8px;
  border: 1px solid #eee;
  cursor: pointer;
}

.item.active {
  border-color: #1f5ed6;
  background: #eef3ff;
}

.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.title {
  font-weight: 600;
}

.meta {
  font-size: 12px;
  color: #777;
  margin-top: 6px;
}

/* 북마크 별 */
.star {
  border: none;
  background: transparent;
  cursor: pointer;
  font-size: 18px;
  opacity: 0.35;
  line-height: 1;
}

.star.on {
  opacity: 1;
}

.detail {
  flex: 1;
  background: white;
  border-radius: 12px;
  padding: 14px;
  min-height: 0;
  overflow: hidden;
}

.detailHint {
  color: #666;
}

/* ✅ F03: 오른쪽 독립 스크롤 */
.detailCard {
  height: 100%;
  overflow-y: auto;
}

.detailTitle {
  margin: 0 0 10px;
}

.detailDesc {
  color: #444;
  line-height: 1.5;
}

.detailMeta {
  margin-top: 10px;
  color: #666;
}

.detailLink {
  display: inline-block;
  margin-top: 12px;
}
</style>
