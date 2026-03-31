<template>
  <el-config-provider :locale="locale">
    <router-view />
  </el-config-provider>
</template>

<script setup>
import fr from 'element-plus/dist/locale/fr.mjs'
const locale = fr
</script>

<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; background: #f5f7fa; }
:root {
  --sidebar-bg: #1a1f2e;
  --sidebar-hover: #252d3f;
  --sidebar-active: #3b82f6;
  --primary: #3b82f6;
  --success: #10b981;
  --warning: #f59e0b;
  --danger: #ef4444;
}
</style>
