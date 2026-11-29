import { Ep02 } from "./episodes/Ep02";

// One file per episode in src/episodes/, each rendering its own <Composition>.
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Ep02 />
    </>
  );
};
