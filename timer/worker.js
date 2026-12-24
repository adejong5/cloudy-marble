// Starts the "Refresh cloud map" workflow on time, because GitHub's own schedule often runs late or not at all.
// Needs the secret GITHUB_TOKEN: a fine-grained token for this repository only, with Actions set to read and write.
const URL = 'https://api.github.com/repos/adejong5/cloudy-marble/actions/workflows/refresh.yml/dispatches'

export default {
  async scheduled(event, env) {
    if (!env.GITHUB_TOKEN) throw new Error('The GITHUB_TOKEN secret is not set')
    const res = await fetch(URL, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${env.GITHUB_TOKEN}`,
        Accept: 'application/vnd.github+json',
        'User-Agent': 'refresh-timer',
      },
      body: JSON.stringify({ ref: 'main' }),
    })
    // throwing marks the run as failed in the Cloudflare dashboard
    if (!res.ok) throw new Error(`GitHub answered ${res.status}: ${await res.text()}`)
    console.log('Refresh started')
  },
}
