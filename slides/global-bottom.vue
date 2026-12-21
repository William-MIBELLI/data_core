<template>
  <footer
    v-if="$slidev.nav.currentPage > 1"
    class="fixed bottom-3 right-5 z-50 text-xs font-mono text-slate-400/80 select-none pointer-events-none"
  >
    DATA CORE · {{ $slidev.nav.currentPage }} / {{ $slidev.nav.total }}
  </footer>
</template>
