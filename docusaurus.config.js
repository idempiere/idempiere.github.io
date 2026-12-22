// @ts-check
// Note: type annotations allow type checking and IDEs autocompletion

const { themes: prismThemes } = require('prism-react-renderer');

// Docs folders left out of llms.txt and the per-page Markdown copies:
// release notes and migration notes before iDempiere 9. Also passed to the
// client so the copy-as-Markdown buttons know which pages have no .md file.
const llmsExcludedDirs = [
  'new-features/v1.0',
  'new-features/v2.0',
  'new-features/v2.1',
  'new-features/v3.0',
  'new-features/v4.1',
  'new-features/v5.1',
  'new-features/v6.2',
  'new-features/v7.1',
  'new-features/v8.2',
  'migration-notes/v1.0',
  'migration-notes/v3.1',
  'migration-notes/v7.1',
  'migration-notes/v8.2',
];

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'iDempiere Open Source ERP',
  tagline: 'Community Powered Documentation',
  favicon: 'img/logo.png',

  // Set the production url of your site here
  url: 'https://docs.idempiere.org',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: '/',

  // GitHub pages deployment config.
  // If you aren't using GitHub pages, you don't need these.
  organizationName: 'idempiere', // Usually your GitHub org/user name.
  projectName: 'idempiere.github.io', // Usually your repo name.
  deploymentBranch: 'gh-pages',
  trailingSlash: false,

  onBrokenLinks: 'throw',
  markdown: {
    hooks: {
      onBrokenMarkdownLinks: 'warn',
    },
  },

  plugins: [
    require.resolve('docusaurus-lunr-search'),
    [
      '@docusaurus/plugin-client-redirects',
      {
        redirects: require('./redirects.js'),
      },
    ],
    [
      '@docusaurus/plugin-pwa',
      {
        offlineModeActivationStrategies: [
          'appInstalled',
          'standalone',
          'queryString',
        ],
        // The MCP index is not published to GitHub Pages (deploy.yml).
        injectManifestConfig: {
          globIgnores: ['**/node_modules/**/*', 'mcp/**'],
        },
        pwaHead: [
          {
            tagName: 'link',
            rel: 'icon',
            href: '/img/logo.png',
          },
          {
            tagName: 'link',
            rel: 'manifest',
            href: '/manifest.json',
          },
          {
            tagName: 'meta',
            name: 'theme-color',
            content: '#0c5f91',
          },
        ],
      },
    ],
    './plugins/version-compare',
    [
      './plugins/docs-changelog',
      {
        releaseNotesPath: 'docs/new-features',
        compareUrl: '/upgrade/compare',
        tickets: {
          pattern: 'IDEMPIERE-\\d+',
          url: 'https://idempiere.atlassian.net/browse/',
        },
      },
    ],
    [
      'docusaurus-plugin-llms',
      {
        generateLLMsTxt: true,
        generateLLMsFullTxt: true,
        generateMarkdownFiles: true,
        docsDir: 'docs',
        title: 'iDempiere Documentation',
        description:
          'Documentation for iDempiere, an open source ERP: installation, OSGi plug-in development, 2Pack, functional guides and release notes.',
        // Current material first.
        includeOrder: [
          'basic-development/plugin-development/**',
          'migration-notes/v14/**',
          'migration-notes/v13/**',
          'migration-notes/v12/**',
          'basic-installation/**',
        ],
        ignoreFiles: llmsExcludedDirs.map((dir) => `${dir}/**`),
      },
    ],
    [
      // MCP server for AI agents: builds build/mcp/bundle.json, which
      // worker.js serves at /mcp. See wrangler.jsonc.
      'docusaurus-plugin-mcp-server',
      {
        server: {
          name: 'idempiere-docs',
          version: '1.0.0',
          // Public MCP endpoint (route in wrangler.jsonc). MCP_SERVER_URL overrides it.
          url: process.env.MCP_SERVER_URL || 'https://mcp.idempiere.org/mcp',
        },
        excludeRoutes: [
          '/404*',
          '/search*',
          '/docs/tags/**',
          ...llmsExcludedDirs.map((dir) => `/docs/${dir}/**`),
          // Each folder's generated category page (slug v8-2 for folder v8.2).
          ...llmsExcludedDirs.map((dir) => `/docs/${dir.replace(/\./g, '-')}`),
        ],
        // Replaces the plugin defaults, so they are repeated here.
        excludeSelectors: [
          'nav',
          'header',
          'footer',
          'aside',
          '[role="navigation"]',
          '[role="banner"]',
          '[role="contentinfo"]',
          '.theme-doc-toc-mobile',
          // "Copy page as Markdown" and "View as Markdown" buttons.
          '[data-noindex]',
        ],
      },
    ],
  ],

  customFields: {
    llmsExcludedDirs,
  },

  headTags: [
    {
      tagName: 'script',
      attributes: { type: 'application/ld+json' },
      innerHTML: JSON.stringify({
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        name: 'iDempiere Documentation',
        url: 'https://docs.idempiere.org',
        publisher: {
          '@type': 'Organization',
          name: 'iDempiere',
          url: 'https://www.idempiere.org',
        },
      }),
    },
  ],

  // Even if you don't use internalization, you can use this field to set useful
  // metadata like html lang. For example, if your site is Chinese, you may want
  // to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        blog: false,
        docs: {
          sidebarPath: require.resolve('./sidebars.js'),
          // Leave the business-overview folder out of the main Docs sidebar. It has
          // its own sidebar (businessSidebar) and navbar entry.
          async sidebarItemsGenerator({defaultSidebarItemsGenerator, ...args}) {
            const items = await defaultSidebarItemsGenerator(args);
            if (args.item.dirName !== '.') {
              return items;
            }
            const inBusinessOverview = (item) =>
              (item.type === 'doc' && item.id.startsWith('business-overview/')) ||
              (item.type === 'category' && item.items.some(inBusinessOverview));
            return items.filter((item) => !inBusinessOverview(item));
          },
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          editUrl:
            'https://github.com/idempiere/idempiere.github.io/tree/main/',
          showLastUpdateTime: true,
          // Marks standalone images, so custom.css frames them and leaves
          // images inside a sentence inline.
          rehypePlugins: [require('./src/plugins/rehype-image-frame')],
        },
        sitemap: {
          lastmod: 'date',
          ignorePatterns: ['/docs/tags/**'],
        },
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      // Replace with your project's social card
      image: 'img/idempiere-social-card.jpg',
      docs: {
        sidebar: {
          // Readers can collapse the sidebar to focus on the page.
          hideable: true,
        },
      },
      navbar: {
        title: 'iDempiere',
        logo: {
          alt: 'iDempiere Logo',
          src: 'img/logo.png',
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'tutorialSidebar',
            position: 'left',
            label: 'Docs',
          },
          {
            type: 'docSidebar',
            sidebarId: 'businessSidebar',
            position: 'left',
            label: 'Business overview',
          },
          {
            to: '/upgrade/compare',
            position: 'left',
            label: 'Compare versions',
          },
          {
            to: '/updates',
            position: 'left',
            label: 'Docs changelog',
          },
          // Right
          {
            href: 'https://github.com/idempiere/idempiere',
            label: 'GitHub',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Docs',
            items: [
              {
                label: 'Basic installation guide',
                to: '/docs/basic-installation',
              },
              {
                label: 'Basic functional guide',
                to: '/docs/basic-functional',
              },
              {
                label: 'Basic developer guide',
                to: '/docs/basic-development',
              },
            ],
          },
          {
            title: 'Community',
            items: [
              {
                label: 'Google Groups',
                href: 'https://groups.google.com/g/idempiere',
              },
              {
                label: 'Mattermost',
                href: 'https://mattermost.idempiere.org/',
              },
              {
                label: 'Facebook',
                href: 'https://www.facebook.com/groups/idempiere/',
              },
              {
                label: 'Twitter',
                href: 'https://x.com/idempiere',
              },
              {
                label: 'Youtube',
                href: 'https://www.youtube.com/channel/UCRdFTCB3yc_ni8EBXyhVqfQ',
              },
              {
                label: 'LinkedIn',
                href: 'https://www.linkedin.com/groups/5146317/',
              },
            ],
          },
          {
            title: 'More',
            items: [
              {
                label: 'GitHub',
                href: 'https://github.com/idempiere/idempiere',
              },
            ],
          },
        ],
        copyright: `Copyright © ${new Date().getFullYear()} iDempiere<br/>Illustrations by <a href="https://storyset.com">Storyset</a>`,
      },
      prism: {
        theme: prismThemes.github,
        // Neutral dark background that matches the site's dark greys.
        darkTheme: prismThemes.vsDark,
        // Not in the default bundle; Java, shell and SQL are the most
        // used languages in these docs.
        // Keep in sync with MD040 allowed_languages in .markdownlint-cli2.jsonc.
        additionalLanguages: ['java', 'bash', 'sql', 'properties', 'diff', 'nginx', 'groovy', 'docker'],
      },
    }),
};

module.exports = config;
