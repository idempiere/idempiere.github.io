import React from 'react';
import Link from '@docusaurus/Link';
import styles from './styles.module.css';

/**
 * Grid of linked cards for landing and section pages.
 * Usage in MDX:
 *   <CardGrid items={[{title: 'Use iDempiere', to: '/docs/use', description: '...', label: 'Business users'}]} />
 * In docs pages, wrap a Markdown list instead. The Markdown copy of the page then keeps the links:
 * Each item has three paragraphs: **label**, [title](./page.md) and description.
 */
export function Card({title, to, description, label}) {
  return (
    <Link className={styles.card} to={to}>
      {label && <span className={styles.label}>{label}</span>}
      <span className={styles.title}>{title}</span>
      {description && <span className={styles.description}>{description}</span>}
    </Link>
  );
}

export default function CardGrid({items, children, columns = 3}) {
  if (children) {
    return (
      <div className={styles.list} style={{'--card-columns': columns}}>
        {children}
      </div>
    );
  }
  return (
    <div className={styles.grid} style={{'--card-columns': columns}}>
      {items.map((item) => (
        <Card key={item.to} {...item} />
      ))}
    </div>
  );
}
