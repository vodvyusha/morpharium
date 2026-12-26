import { Button } from '@/shared/ui/Button';
import {Switch} from '@/shared/ui/Switch';
import {Logo} from '@/shared/ui/Logo';

export default function App() {
  return (
    <>
      <h1>Morpharium</h1>
      <Logo style={{ padding: '20px 30px' }}></Logo>

      <Switch>
      </Switch>

      <Button variant="secondary" size="medium" style={{ width: '434 x' }}>
        Сбросить
      </Button>

      <Button variant="primary" size="medium" style={{ width: '225px' }}>
        Загрузить пример
      </Button>

      <Button variant="secondary" size="small" style={{ width: '290px' }}>
        Загрузить пример
      </Button>
    </>
  )

}
