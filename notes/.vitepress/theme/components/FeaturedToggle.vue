<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useData } from "vitepress";

const { page, frontmatter } = useData();
const isDev = import.meta.env.DEV;
const featured = ref(frontmatter.value.top === true);
const busy = ref(false);
const error = ref("");

const isArticle = computed(() => {
  const rel = page.value.relativePath || "";
  return rel.endsWith(".md") && rel !== "index.md" && !rel.startsWith("@pages/");
});

watch(
  () => page.value.relativePath,
  () => {
    featured.value = frontmatter.value.top === true;
    error.value = "";
    notifyFeaturedChange(featured.value);
  },
  { immediate: true, flush: "post" }
);

function notifyFeaturedChange(active: boolean) {
  if (typeof window === "undefined") return;
  window.dispatchEvent(new CustomEvent("tk-featured-change", { detail: { route: page.value.path, featured: active } }));
}

async function toggle() {
  if (!isArticle.value || busy.value) return;
  busy.value = true;
  error.value = "";
  const next = !featured.value;

  try {
    const response = await fetch("/__featured", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: page.value.relativePath, featured: next }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || `请求失败（${response.status}）`);

    featured.value = data.featured === true;
    notifyFeaturedChange(featured.value);
  } catch (err: any) {
    error.value = err?.message || "保存失败，请查看终端日志";
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div v-if="isDev && isArticle" class="tk-featured-toggle">
    <button
      type="button"
      class="tk-featured-toggle__button tk-article-share__button flx-center"
      :class="{ 'is-featured': featured }"
      :aria-label="featured ? '取消精选' : '设为精选'"
      :aria-pressed="featured"
      :disabled="busy"
      @click="toggle"
    >
      <div class="flx-center">
        <i class="tk-icon tk-featured-toggle__star" style="margin-right: 4px">
          <svg width="1em" height="1em" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <path d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5-5.8-3.1-5.8 3.1 1.1-6.5L2.6 9.4l6.5-.9L12 2.6z" />
          </svg>
        </i>
        {{ featured ? "取消精选" : "设为精选" }}
      </div>
    </button>
    <span v-if="busy" class="tk-featured-toggle__hint">保存中…</span>
    <span v-if="error" class="tk-featured-toggle__error" role="alert">{{ error }}</span>
  </div>
</template>
