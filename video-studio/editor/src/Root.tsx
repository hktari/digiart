import { Ep02 } from "./episodes/Ep02";
import { Ep03 } from "./episodes/Ep03";
import { Ep03Clips34 } from "./episodes/Ep03Clips34";
import { StickerKits } from "./promos/StickerKits";

// One file per episode in src/episodes/, each rendering its own <Composition>.
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Ep02 />
      <Ep03 />
      <Ep03Clips34 />
      <StickerKits />
    </>
  );
};
