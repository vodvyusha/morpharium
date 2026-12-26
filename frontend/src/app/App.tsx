import { Button } from '@/shared/ui/Button';
import {Switch} from '@/shared/ui/Switch';

export default function App() {
  return (
    <>
      <h1>Morpharium</h1>

      <Switch>
      </Switch>

      <Button variant="secondary" size="medium" style={{ width: '434 px' }}>
        Сбросить
      </Button>

      <Button variant="primary" size="medium" style={{ width: '225 px' }}>
        Загрузить пример
      </Button>

      <Button variant="secondary" size="small" style={{ width: '290 px' }}>
        Загрузить пример
      </Button>
    </>
  )

}
