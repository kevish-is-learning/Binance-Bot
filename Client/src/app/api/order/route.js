import { exec } from 'child_process';
import { promisify } from 'util';
import path from 'path';

const execAsync = promisify(exec);

export async function POST(request) {
  try {
    const body = await request.json();
    const { symbol, side, type, quantity, price } = body;

    if (!symbol || !side || !type || !quantity) {
      return Response.json({ success: false, error: 'Missing required fields' }, { status: 400 });
    }

    let cmd = `python3 cli.py order --symbol ${symbol} --side ${side} --type ${type} --quantity ${quantity}`;
    if (price && type === 'LIMIT') {
      cmd += ` --price ${price}`;
    }

    const { stdout, stderr } = await execAsync(cmd, {
      cwd: path.resolve(process.cwd(), '..'),
    });

    return Response.json({ success: true, result: stdout, error: stderr });
  } catch (error) {
    console.error('Exec error:', error);
    return Response.json({ success: false, error: error.message }, { status: 500 });
  }
}
