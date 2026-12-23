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
  {label: 'Business users', title: 'Use iDempiere', to: '/docs/start-here/for-business-users',
    description: 'Log in, work with windows and records, and learn the basic vocabulary.'},
  {label: 'Implementers', title: 'Configure and implement', to: '/docs/start-here/for-implementers',
    description: 'Set up iDempiere for an organization: settings, languages, widgets and plug-ins.'},
  {label: 'Administrators', title: 'Install and operate', to: '/docs/start-here/for-administrators',
    description: 'Install with Docker or the installers, secure the server and upgrade it.'},
  {label: 'Developers', title: 'Develop plug-ins', to: '/docs/start-here/for-developers',
    description: 'Build OSGi plug-ins, ship them with 2Pack and look up how core works.'},
  {label: 'Contributors', title: 'Contribute', to: '/docs/start-here/for-contributors',
    description: 'Report bugs, contribute code, review, translate and write documentation.'},
  {label: 'Releases', title: 'What changed', to: '/docs/releases',
    description: 'New features, migration notes and changelogs for every version.'},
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
