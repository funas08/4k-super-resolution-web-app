import { useState } from 'react'

type UploadState = 'idle' | 'uploading' | 'processing' | 'done'

type OutputFormat = 'png' | 'jpeg'

const apiBase = import.meta.env.VITE_API_BASE_URL || ''

function App() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [outputFormat, setOutputFormat] = useState<OutputFormat>('png')
  const [error, setError] = useState<string | null>(null)
  const [status, setStatus] = useState<UploadState>('idle')
  const [progress, setProgress] = useState<number>(0)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [downloadName, setDownloadName] = useState('superres.png')

  const validateAspectRatio = (file: File): Promise<boolean> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => {
        const image = new Image()
        image.onload = () => {
          const ratio = image.width / image.height
          resolve(Math.abs(ratio - 16 / 9) < 0.01)
        }
        image.onerror = () => reject(new Error('Invalid image file.'))
        image.src = reader.result as string
      }
      reader.onerror = () => reject(new Error('Failed to load file.'))
      reader.readAsDataURL(file)
    })
  }

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    setError(null)
    setPreviewUrl(null)
    setStatus('idle')
    setProgress(0)

    const file = event.target.files?.[0] ?? null
    if (!file) {
      setSelectedFile(null)
      return
    }

    if (!['image/png', 'image/jpeg'].includes(file.type)) {
      setError('PNG または JPEG 形式の画像を選択してください。')
      setSelectedFile(null)
      return
    }

    try {
      const isValidRatio = await validateAspectRatio(file)
      if (!isValidRatio) {
        setError('入力画像は 16:9 のアスペクト比である必要があります。')
        setSelectedFile(null)
        return
      }
    } catch (err) {
      setError('画像の読み込みに失敗しました。別のファイルを試してください。')
      setSelectedFile(null)
      return
    }

    setSelectedFile(file)
  }

  const handleUpload = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)

    if (!selectedFile) {
      setError('先に画像を選択してください。')
      return
    }

    setStatus('uploading')
    setProgress(0)

    const formData = new FormData()
    formData.append('file', selectedFile)
    formData.append('output_format', outputFormat)

    const xhr = new XMLHttpRequest()
    xhr.open('POST', `${apiBase}/api/upscale`)
    xhr.responseType = 'blob'

    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable) {
        setProgress(Math.round((event.loaded / event.total) * 100))
      }
    }

    xhr.onloadstart = () => {
      setStatus('uploading')
      setProgress(0)
    }

    xhr.onload = async () => {
      if (xhr.status === 200) {
        setStatus('processing')
        setProgress(100)
        const blob = xhr.response
        const url = URL.createObjectURL(blob)
        setPreviewUrl(url)
        setDownloadName(`superres.${outputFormat}`)
        setStatus('done')
      } else {
        let message = 'サーバー側でエラーが発生しました。'
        try {
          const text = await xhr.response.text()
          const payload = JSON.parse(text)
          message = payload.detail || message
        } catch {
          // ignore parse error
        }
        setError(message)
        setStatus('idle')
        setProgress(0)
      }
    }

    xhr.onerror = () => {
      setError('アップロードに失敗しました。ネットワークを確認してください。')
      setStatus('idle')
      setProgress(0)
    }

    xhr.send(formData)
  }

  return (
    <main className="app-shell">
      <section className="card">
        <h1>4K Super-Resolution</h1>
        <p>16:9 画像をアップロードして、Real-ESRGAN で 3840×2160 に変換します。</p>

        <form onSubmit={handleUpload} className="form-grid">
          <label>
            画像を選択
            <input type="file" accept="image/png,image/jpeg" onChange={handleFileChange} />
          </label>

          <label>
            出力形式
            <select value={outputFormat} onChange={(event) => setOutputFormat(event.target.value as OutputFormat)}>
              <option value="png">PNG</option>
              <option value="jpeg">JPEG</option>
            </select>
          </label>

          <button type="submit" disabled={!selectedFile || status === 'uploading' || status === 'processing'}>
            変換開始
          </button>
        </form>

        {status !== 'idle' && (
          <div className="progress-card">
            <div className="progress-label">{status === 'uploading' ? 'アップロード中...' : status === 'processing' ? '処理中...' : '完了'}</div>
            <progress value={progress} max={100} />
            <span>{progress}%</span>
          </div>
        )}

        {error && <div className="error-box">{error}</div>}

        {previewUrl && (
          <div className="preview-panel">
            <h2>変換結果</h2>
            <img src={previewUrl} alt="4K preview" />
            <a className="download-button" href={previewUrl} download={downloadName}>
              {downloadName} をダウンロード
            </a>
          </div>
        )}
      </section>
    </main>
  )
}

export default App
