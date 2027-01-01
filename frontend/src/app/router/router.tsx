import { createBrowserRouter } from "react-router";
import { ConstructorPage } from '@/pages/ConstructorPage';
import { OffspringPage } from '@/pages/OffspringPage';
import { CollectionPage } from '@/pages/CollectionPage';
import { NotFoundPage } from '@/pages/NotFoundPage';
import { MainLayout } from '@/app/layouts/MainLayout';

export const router = createBrowserRouter([
  {
    path: "/",
    element: <MainLayout/>,
    children: [
      {index: true, element: <ConstructorPage />},
      {path: "offspring", element: <OffspringPage />},
      {path: "collection", element: <CollectionPage />},
      {path: "*", element: <NotFoundPage />},
    ]
  }
]);
