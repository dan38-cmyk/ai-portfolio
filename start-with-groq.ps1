Set-Location -LiteralPath $PSScriptRoot
$secureGroqKey = Read-Host 'Paste your Groq API key (input hidden)' -AsSecureString
$keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureGroqKey)
try { $env:GROQ_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer) }
if (-not $env:GROQ_API_KEY) { Write-Host 'No key entered.'; exit 1 }
try { python studio.py run --port 8002 }
finally { Remove-Item Env:GROQ_API_KEY -ErrorAction SilentlyContinue }
