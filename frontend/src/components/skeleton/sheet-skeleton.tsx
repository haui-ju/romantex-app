import detail from "@/components/detail/fabric-detail.module.css";

import { Bone } from "./bone";
import styles from "./skeleton.module.css";

export function SheetSkeleton() {
  return (
    <div aria-busy="true" className={detail.body}>
      <Bone className={detail.photo} />
      <div className={detail.sheet}>
        <Bone className={styles.title} />
        <Bone className={styles.line} />
        <Bone className={styles.price} />
        <Bone className={styles.palette} />
        <Bone className={styles.specs} />
      </div>
    </div>
  );
}
