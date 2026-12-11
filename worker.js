// Cloudflare Worker that serves the MCP endpoint for AI agents.
// The site itself stays on GitHub Pages: every other path redirects there.
// Run `npm run build` first: wrangler inlines build/mcp/bundle.json.
import { createWebRequestHandler } from 'docusaurus-plugin-mcp-server/adapters';
import bundle from './build/mcp/bundle.json' with { type: 'json' };

const SITE = 'https://docs.idempiere.org';
const mcp = createWebRequestHandler({ artifacts: bundle });

export default {
  fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === '/mcp' || url.pathname === '/mcp/') {
      return mcp(request);
    }
    return Response.redirect(SITE + url.pathname + url.search, 301);
  },
};
