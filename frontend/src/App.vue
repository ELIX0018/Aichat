<template>
  <div class="chat-container">
    <div class="chat-header">
      <h1>
        <span class="header-icon">🤖</span>
        AI Chat 对话工具
      </h1>
      <button class="settings-button" @click="showSettings = true">
        ⚙️
      </button>
    </div>
    
    <div class="chat-messages" ref="messagesContainer">
      <div v-if="messages.length === 0" class="welcome-message">
        <div class="welcome-icon">💬</div>
        <h2>欢迎使用 AI Chat</h2>
        <p>
          请先点击右上角的设置按钮，配置您的 API 信息。
          配置完成后即可开始与 AI 进行对话。
        </p>
      </div>
      
      <div
        v-for="(message, index) in messages"
        :key="index"
        class="message"
        :class="message.role"
      >
        <div class="message-avatar">
          {{ message.role === 'user' ? '👤' : '🤖' }}
        </div>
        <div 
          v-if="message.role === 'assistant' && !message.content" 
          class="typing-indicator"
        >
          <span></span>
          <span></span>
          <span></span>
        </div>
        <div 
          v-else 
          class="message-content" 
          v-html="formatMessage(message.content)"
        ></div>
      </div>
    </div>
    
    <div class="chat-input">
      <div class="input-area">
        <textarea
          v-model="inputMessage"
          placeholder="请输入您的消息..."
          @keydown.enter.exact="handleSend"
          @keydown.enter.shift.prevent="handleNewLine"
          :disabled="isTyping"
          ref="inputArea"
        ></textarea>
      </div>
      <button
        class="send-button"
        @click="handleSend"
        :disabled="isTyping || !inputMessage.trim() || !checkSettings"
      >
        📤
      </button>
    </div>
    
    <el-dialog
      v-model="showSettings"
      title="设置"
      width="700px"
      class="settings-dialog"
      :close-on-click-modal="false"
    >
      <el-form
        :model="formSettings"
        label-width="100px"
        class="settings-form"
      >
        <el-form-item label="供应商" class="form-item">
          <el-select
            v-model="formSettings.provider"
            placeholder="请选择供应商"
            style="width: 100%"
            @change="handleProviderChange"
          >
            <el-option label="OpenAI" value="openai" />
            <el-option label="Azure OpenAI" value="azure" />
            <el-option label="Claude" value="claude" />
            <el-option label="其他（兼容OpenAI格式）" value="custom" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="API 链接" class="form-item">
          <el-input
            v-model="formSettings.apiBase"
            placeholder="请输入 API 链接，支持多种格式"
            :disabled="formSettings.provider === 'openai'"
          />
          <div style="margin-top: 8px; color: #909399; font-size: 13px;">
            <div>💡 支持以下格式：</div>
            <div>• 基础链接：https://api.openai.com</div>
            <div>• 带v1路径：https://api.openai.com/v1</div>
            <div>• 完整路径：https://api.openai.com/v1/chat/completions</div>
          </div>
        </el-form-item>
        
        <el-form-item label="API 密钥" class="form-item">
          <el-input
            v-model="formSettings.apiKey"
            type="password"
            placeholder="请输入您的 API 密钥"
            show-password
          />
        </el-form-item>
        
        <el-form-item label="模型" class="form-item">
          <el-select
            v-model="formSettings.model"
            placeholder="请选择或输入模型"
            style="width: 100%"
            allow-create
            filterable
          >
            <el-option v-if="formSettings.provider === 'openai'" label="gpt-3.5-turbo" value="gpt-3.5-turbo" />
            <el-option v-if="formSettings.provider === 'openai'" label="gpt-4" value="gpt-4" />
            <el-option v-if="formSettings.provider === 'openai'" label="gpt-4-turbo" value="gpt-4-turbo" />
            <el-option v-if="formSettings.provider === 'claude'" label="claude-3-opus" value="claude-3-opus" />
            <el-option v-if="formSettings.provider === 'claude'" label="claude-3-sonnet" value="claude-3-sonnet" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <div class="settings-footer">
          <el-button @click="showSettings = false">取消</el-button>
          <el-button type="primary" @click="saveSettings">保存设置</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { marked } from 'marked'
import { ElMessage } from 'element-plus'
import { useSettingsStore } from './store'
import { sendChatMessage } from './services/api'

const settingsStore = useSettingsStore()

const showSettings = ref(false)
const messages = ref([])
const inputMessage = ref('')
const isTyping = ref(false)
const messagesContainer = ref(null)
const inputArea = ref(null)

const formSettings = ref({
  provider: settingsStore.provider,
  apiKey: settingsStore.apiKey,
  apiBase: settingsStore.apiBase,
  model: settingsStore.model
})

const checkSettings = computed(() => {
  return settingsStore.apiKey && 
         (settingsStore.apiBase || settingsStore.provider === 'openai')
})

watch(showSettings, (val) => {
  if (val) {
    formSettings.value = {
      provider: settingsStore.provider,
      apiKey: settingsStore.apiKey,
      apiBase: settingsStore.apiBase,
      model: settingsStore.model
    }
  }
})

const handleProviderChange = (provider) => {
  if (provider === 'openai') {
    formSettings.value.apiBase = ''
  }
}

const saveSettings = () => {
  if (!formSettings.value.apiKey) {
    ElMessage.error('请输入 API 密钥')
    return
  }
  
  if (formSettings.value.provider !== 'openai' && !formSettings.value.apiBase) {
    ElMessage.error('请输入 API 链接')
    return
  }
  
  if (!formSettings.value.model) {
    ElMessage.error('请选择或输入模型')
    return
  }
  
  settingsStore.updateSettings(formSettings.value)
  ElMessage.success('设置已保存')
  showSettings.value = false
}

const formatMessage = (content) => {
  if (!content) return ''
  return marked.parse(content)
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const handleNewLine = () => {
  inputMessage.value += '\n'
}

const handleSend = async () => {
  if (!inputMessage.value.trim() || isTyping.value) return
  
  if (!checkSettings.value) {
    ElMessage.warning('请先配置 API 设置')
    showSettings.value = true
    return
  }
  
  const userMessage = inputMessage.value.trim()
  inputMessage.value = ''
  
  messages.value.push({
    role: 'user',
    content: userMessage
  })
  
  await scrollToBottom()
  
  isTyping.value = true
  
  try {
    const assistantMessage = {
      role: 'assistant',
      content: ''
    }
    messages.value.push(assistantMessage)
    
    const response = await sendChatMessage(messages.value, {
      apiKey: settingsStore.apiKey,
      apiBase: settingsStore.apiBase || 'https://api.openai.com',
      model: settingsStore.model
    })
    
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let fullContent = ''
    
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      
      const chunk = decoder.decode(value)
      const lines = chunk.split('\n')
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            if (data.error) {
              let errorMessage = data.error
              if (data.error.includes('404')) {
                errorMessage = 'API链接无效 (404)。请检查：\n1. API链接是否正确\n2. 模型名称是否正确\n3. 供应商是否支持该端点'
              } else if (data.error.includes('401')) {
                errorMessage = 'API密钥无效或已过期 (401)'
              } else if (data.error.includes('429')) {
                errorMessage = '请求过于频繁，请稍后再试 (429)'
              }
              throw new Error(errorMessage)
            }
            if (data.content) {
              fullContent += data.content
              const lastMessage = messages.value[messages.value.length - 1]
              if (lastMessage && lastMessage.role === 'assistant') {
                lastMessage.content = fullContent
              }
              await scrollToBottom()
            }
            if (data.done) {
              break
            }
          } catch (e) {
            if (e.message.includes('[DONE]')) {
              continue
            }
            if (e.message.includes('API')) {
              throw e
            }
            console.error('解析消息失败:', e)
          }
        }
      }
    }
  } catch (error) {
    ElMessage.error(`发送消息失败: ${error.message}`)
    messages.value.pop()
  } finally {
    isTyping.value = false
    await scrollToBottom()
  }
}
</script>

<style>
</style>
