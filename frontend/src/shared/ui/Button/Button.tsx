import type { ComponentPropsWithoutRef } from 'react';
import styles from './Button.module.css';

interface ButtonProps extends ComponentPropsWithoutRef<'button'> {
  variant?: 'primary' | 'secondary';
  size?: 'small' | 'medium';
}

export function Button(props: ButtonProps) {
  const {
    variant = 'primary',
    size = 'medium',
    type = 'button',
    children,
    className = '',
    ...restProps
  } = props;

  return (
    <button type={type} className={`${styles.button} ${styles[variant]} ${styles[size]} ${className}`} {...restProps}>
      {children}
    </button>
  )
}