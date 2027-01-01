import { make } from './core.js'
let key = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || ''
try { const k = JSON.parse(Deno.env.get('SUPABASE_SECRET_KEYS') || '{}'); key = key || k.default || (Object.values(k)[0] as string) || '' } catch { /* old style keys */ }
Deno.serve(make({ url: Deno.env.get('SUPABASE_URL')!, key, el: Deno.env.get('ELEVENLABS_API_KEY')!, fetch }))
