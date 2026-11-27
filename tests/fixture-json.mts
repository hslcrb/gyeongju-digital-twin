/** Narrow the untyped JSON boundary to the exact data contract used by a test. */
export function parseFixture<T>(text: string): T {
  const decoded: unknown=JSON.parse(text);
  if(typeof decoded!=='object'||decoded===null)throw Error('Expected a JSON object or array');
  return decoded as T;
}
