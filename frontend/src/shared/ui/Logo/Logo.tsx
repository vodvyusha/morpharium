import type { ComponentPropsWithoutRef } from 'react';
import logo from '@/shared/assets/morpharium.svg';
import styles from './Logo.module.css';

type LogoProps = Omit<ComponentPropsWithoutRef<'a'>, 'href'>;

export function Logo({
  className = '',
  ...restProps
}: LogoProps) {
  return (
    <a
      {...restProps}
      className={`${styles.logo} ${className}`}
      href="/"
    >
      <img src={logo} alt="" width={44} height={44} />
      <span>
        Morpharium
      </span>
    </a>
  )
}
