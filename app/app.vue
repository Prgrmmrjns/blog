<script setup lang="ts">
useHead({
  script: [
    {
      innerHTML: `(function(){var t=localStorage.getItem('theme');var d=t!=='light';document.documentElement.classList.toggle('dark',d);})();`,
      tagPosition: "head",
    },
  ],
});
</script>

<template>
  <div class="min-h-screen bg-paper text-slate-900 dark:bg-lab-bg dark:text-cream">
    <Navbar />
    <main class="pt-16">
      <NuxtPage />
    </main>
  </div>
</template>
