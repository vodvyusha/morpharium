import type { ComponentPropsWithoutRef } from 'react';
import { Link } from 'react-router';
import logo from '@/shared/assets/morpharium.svg';
import styles from './Logo.module.css';

type LogoProps = Omit<ComponentPropsWithoutRef<typeof Link>, 'to'>;

export function Logo({
  className = '',
  ...restProps
}: LogoProps) {
  return (
    <Link
      {...restProps}
      className={`${styles.logo} ${className}`}
      to="/"
    >
      <img src={logo} alt="" width={44} height={44} />
      <span>
        Morpharium
      </span>
    </Link>
  )
}
