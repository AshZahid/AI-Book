import React, { ReactNode } from 'react';
import clsx from 'clsx';
import Layout from '@theme/Layout';
import PersonalizationBar from '@site/src/components/PersonalizationBar';
import RagChatbot from '@site/src/components/RagChatbot';
import ThreeColumnLayout from '@site/src/components/ThreeColumnLayout';

type DocPageLayoutProps = {
  children: ReactNode;
  title: string;
  description: string;
  sidebar?: ReactNode;
  toc?: ReactNode;
};

const DocPageLayout: React.FC<DocPageLayoutProps> = ({
  children,
  title,
  description,
  sidebar,
  toc
}) => {
  return (
    <Layout title={title} description={description}>
      <PersonalizationBar />
      <ThreeColumnLayout
        leftColumn={sidebar}
        rightColumn={toc}
      >
        <div className={clsx('container', 'padding-vert--lg')}>
          <div className="row">
            <div className="col">
              {children}
            </div>
          </div>
        </div>
      </ThreeColumnLayout>
      <RagChatbot />
    </Layout>
  );
};

export default DocPageLayout;