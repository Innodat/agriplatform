// Create-once host adapter. Bind the real host session in the consuming Auth story.
// Explicit browser fixture sessions are test data, never runtime authentication.
import type {LauncherSession} from '@platform/ui-business';
export function useLauncherSession():{session:LauncherSession|null;loading:boolean}{
 return {session:null,loading:false};
}
