import { defineStore } from 'pinia'

export const useSettingsStore = defineStore('settings', {
  state: () => ({
    provider: 'openai',
    apiKey: '',
    apiBase: '',
    model: 'gpt-3.5-turbo'
  }),
  
  actions: {
    updateSettings(settings) {
      this.provider = settings.provider || this.provider
      this.apiKey = settings.apiKey || this.apiKey
      this.apiBase = settings.apiBase || this.apiBase
      this.model = settings.model || this.model
    },
    
    resetSettings() {
      this.provider = 'openai'
      this.apiKey = ''
      this.apiBase = ''
      this.model = 'gpt-3.5-turbo'
    }
  },
  
  persist: true
})
