import React from 'react';
import DocItem from '@theme-original/DocItem';
import Giscus from '@giscus/react';
import { useColorMode } from '@docusaurus/theme-common';
import { useTitleFormatter } from '@docusaurus/theme-common/internal';

export default function DocItemWrapper(props) {
  const { colorMode } = useColorMode();
  // Same text as the browser tab title. With mapping="title", Giscus reads
  // document.title itself, sometimes before Docusaurus has updated it, and
  // then shows the comments of another page.
  const pageTitle = useTitleFormatter().format(props.content.metadata.title);
  return (
    <>
      <DocItem {...props} />
      {/* Wrapper lets custom.css align the comments with the article column. */}
      <section className="doc-comments" aria-label="Comments">
        <Giscus
                id = "comments"
                repo = "idempiere/idempiere.github.io"
                repoId = "R_kgDOJPlqug"
                category = "Announcements"
                categoryId = "DIC_kwDOJPlqus4CXavE"
                mapping = "specific"
                term = {pageTitle}
                strict = "1"
                reactionsEnabled = "1"
                emitMetadata = "0"
                inputPosition = "top"
                theme = {colorMode === 'dark' ? 'transparent_dark' : 'light'}
                lang = "en"
                loading = "lazy"
                crossorigin = "anonymous"
            />
      </section>
    </>
  );
}
