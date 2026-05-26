<template>
  <div class="home-page">
    <div style="width:calc(100vw - 140px)">
      <chat/>
    </div>
  </div>
</template>
<script setup lang="ts">
import chat from './../../component/chat.vue'
</script>

<style scoped>

.home-page {
  width: 100%;
  height: 100vh;
  padding: 10px 20px;
  background: linear-gradient(90deg, #b3dbec, #e3f6fd);
  display: flex;
}

</style>