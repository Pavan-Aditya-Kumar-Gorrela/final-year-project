import React from "react";
import "../App.css";

const Kavach = () => {
  return (
    <div style={styles.container}>
      <h1 className="logo-text">kavach ai</h1>
    </div>
  );
};

const styles = {
  container: {
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
  },
};

export default Kavach;