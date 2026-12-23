import React from 'react';
import Link from '@docusaurus/Link';
import styles from './styles.module.css';

/**
 * Grid of linked cards for landing and section pages.
 * Usage in MDX:
 *   <CardGrid items={[{title: 'Use iDempiere', to: '/docs/use', description: '...', label: 'Business users'}]} />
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

export default function CardGrid({items, columns = 3}) {
  return (
    <div className={styles.grid} style={{'--card-columns': columns}}>
      {items.map((item) => (
        <Card key={item.to} {...item} />
      ))}
    </div>
  );
}
