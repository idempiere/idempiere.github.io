import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import CardGrid from '@site/src/components/CardGrid';

import styles from './index.module.css';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <h1 className="hero__title">{siteConfig.title}</h1>
        <p className="hero__subtitle">{siteConfig.tagline}</p>
        <div className={styles.buttons}>
          <Link
            className="button button--secondary button--lg"
            to="/docs/start-here">
            Start here
          </Link>
          <Link
            className="button button--outline button--lg"
            style={{marginLeft: '0.75rem', color: '#fff', '--ifm-button-border-color': '#fff'}}
            href="https://demo.globalqss.com/webui/">
            Try the demo
          </Link>
        </div>
      </div>
    </header>
  );
}

const PATHS = [
  {label: 'Evaluators', title: 'See if iDempiere fits', to: '/docs/start-here/for-evaluators', description: 'Learn what it does and try the demo in your browser.'},
  {label: 'Business users', title: 'Work with iDempiere', to: '/docs/start-here/for-business-users', description: 'Log in, find your way around windows and records, and learn the vocabulary.'},
  {label: 'Implementers', title: 'Set up iDempiere for a company', to: '/docs/start-here/for-implementers', description: 'Configure settings, languages, widgets and plug-ins.'},
  {label: 'Administrators', title: 'Install and run the server', to: '/docs/start-here/for-administrators', description: 'Install, secure and upgrade an iDempiere server.'},
  {label: 'Developers', title: 'Extend iDempiere', to: '/docs/start-here/for-developers', description: 'Build plug-ins without changing the core.'},
  {label: 'Integrators', title: 'Connect other systems', to: '/docs/start-here/for-integrators', description: 'Use the REST API from another system or your own app.'},
];

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={`${siteConfig.tagline}`}
      description={`${siteConfig.tagline}`}>
      <HomepageHeader />
      <main className="container margin-vert--lg">
        <h2 className="text--center">What do you want to do?</h2>
        <CardGrid items={PATHS} />
      </main>
    </Layout>
  );
}
