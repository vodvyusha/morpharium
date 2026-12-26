import type { ComponentPropsWithoutRef } from 'react';
import styles from './Switch.module.css';

type SwitchProps = Omit<ComponentPropsWithoutRef<'input'>, 'type' | 'role'>;

export function Switch({
  className = '',
  ...restProps
}: SwitchProps) {
  return (
    <input
      {...restProps}
      type="checkbox"
      role="switch"
      className={`${styles.switch} ${className}`}
    />
  );
}