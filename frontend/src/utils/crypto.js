import CryptoJS from 'crypto-js'

const SECRET_KEY = 'your_32byte_secret_key_here_make_sure_it_32'

function getKey() {
  let key = CryptoJS.enc.Utf8.parse(SECRET_KEY)
  if (key.words.length < 8) {
    const padding = CryptoJS.enc.Utf8.parse('0'.repeat(32 - SECRET_KEY.length))
    key = CryptoJS.lib.WordArray.create(key.words.concat(padding.words))
  } else if (key.words.length > 8) {
    key = CryptoJS.lib.WordArray.create(key.words.slice(0, 8))
  }
  return key
}

export function encrypt(data) {
  const key = getKey()
  const iv = CryptoJS.enc.Utf8.parse('1234567890123456')
  
  const encrypted = CryptoJS.AES.encrypt(JSON.stringify(data), key, {
    iv: iv,
    mode: CryptoJS.mode.CBC,
    padding: CryptoJS.pad.Pkcs7
  })
  
  return encrypted.toString()
}

export function decrypt(encryptedData) {
  const key = getKey()
  const iv = CryptoJS.enc.Utf8.parse('1234567890123456')
  
  const decrypted = CryptoJS.AES.decrypt(encryptedData, key, {
    iv: iv,
    mode: CryptoJS.mode.CBC,
    padding: CryptoJS.pad.Pkcs7
  })
  
  return JSON.parse(decrypted.toString(CryptoJS.enc.Utf8))
}
