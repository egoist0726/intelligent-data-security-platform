import { defineStore } from "pinia"
export const useAppStore = defineStore("app", {
  state: () => ({ scanInProgress: false, lastScanResult: null }),
  actions: {
    setScanResult(r) { this.lastScanResult = r },
    setScanProgress(v) { this.scanInProgress = v },
  }
})