// import { Button } from '@/shared/ui/Button';
// import {Switch} from '@/shared/ui/Switch';
// import {Logo} from '@/shared/ui/Logo';
import { RouterProvider } from 'react-router/dom';
import { router } from './router/router';

export default function App() {
  return (
    <>
      <RouterProvider router={router} />
    </>
  )

}
