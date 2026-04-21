import { encrypt } from '../utils/crypto'

const API_BASE = ''

export async function sendChatMessage(messages, settings) {
  const data = {
    api_key: settings.apiKey,
    api_base: settings.apiBase,
    model: settings.model,
    messages: messages,
    stream: true
  }
  
  const encryptedData = encrypt(data)
  
  const response = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      encrypted_data: encryptedData
    })
  })
  
  if (!response.ok) {
    throw new Error(`请求失败: ${response.status}`)
  }
  
  return response
}

export async function testConnection(settings) {
  const data = {
    api_key: settings.apiKey,
    api_base: settings.apiBase,
    model: settings.model,
    messages: [{ role: 'user', content: 'Hello' }],
    stream: false
  }
  
  const encryptedData = encrypt(data)
  
  const response = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      encrypted_data: encryptedData
    })
  })
  
  return response.ok
}
