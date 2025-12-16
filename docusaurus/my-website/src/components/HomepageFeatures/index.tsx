import type {ReactNode} from 'react';
import clsx from 'clsx';
import Heading from '@theme/Heading';
import styles from './styles.module.css';

type FeatureItem = {
  title: string;
  Svg: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  description: ReactNode;
};

const FeatureList: FeatureItem[] = [
  {
    title: 'Integrated AI-Robot Systems',
    Svg: require('@site/static/img/undraw_robotics.svg').default,
    description: (
      <>
        Learn to integrate <strong>NVIDIA Isaac Sim</strong> with <strong>Claude Code Agents</strong> for advanced VSLAM and manipulation tasks.
      </>
    ),
  },
  {
    title: 'Edge Computing Optimized',
    Svg: require('@site/static/img/undraw_processor.svg').default,
    description: (
      <>
        Deploy on <strong>Jetson Orin Nano</strong> with optimized performance for real-time robotics applications and AI processing.
      </>
    ),
  },
  {
    title: 'Sensor Fusion & Control',
    Svg: require('@site/static/img/undraw_sensors.svg').default,
    description: (
      <>
        Master <strong>RealSense D435i</strong> integration with VSLAM algorithms and precise actuator control systems.
      </>
    ),
  },
];

function Feature({title, Svg, description}: FeatureItem) {
  return (
    <div className={clsx('col col--4')}>
      <div className="text--center">
        <Svg className={styles.featureSvg} role="img" />
      </div>
      <div className="text--center padding-horiz--md">
        <Heading as="h3">{title}</Heading>
        <p>{description}</p>
      </div>
    </div>
  );
}

export default function HomepageFeatures(): ReactNode {
  return (
    <section className={styles.features}>
      <div className="container">
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>
      </div>
    </section>
  );
}
