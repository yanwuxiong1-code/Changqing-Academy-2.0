<script setup lang="ts">
import { computed } from "vue";
const props = defineProps<{ item: any; base: string; detail?: boolean }>();
const bg = computed(() => {
  const x = props.item,
    p = x.pic ?? (x.kind === "视频" ? 9 : 0);
  const file = x.url && !x.url.endsWith(".mp4") ? x.url : "";
  const path = (props.detail && file) || x.cover || file;
  return path
    ? {
        backgroundImage: "url(" + props.base + path + ")",
        backgroundSize: "cover",
        backgroundPosition: "center",
      }
    : {
        backgroundImage:
          "url(" +
          props.base +
          "/media/" +
          (p < 16 ? "life" : "quiz") +
          ".png)",
        backgroundSize: "408% 408%",
        backgroundPosition:
          (((p % 4) * 102 + 1) / 308) * 100 +
          "% " +
          ((Math.floor((p % 16) / 4) * 102 + 1) / 308) * 100 +
          "%",
      };
});
</script>
<template>
  <span
    role="img"
    :aria-label="item.title + '配图'"
    class="photo"
    :style="bg"
  ></span>
</template>
<style>
.photo {
  display: block;
  aspect-ratio: 3/2;
  border-radius: 14px;
  width: 100%;
  flex-shrink: 0;
  background-color: #ddebe1;
  background-repeat: no-repeat;
}
</style>
