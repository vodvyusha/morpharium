import { Outlet } from "react-router";
import { Logo } from '@/shared/ui/Logo';

export function MainLayout() {
  return (
    <>
      <header>
        <Logo />
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}