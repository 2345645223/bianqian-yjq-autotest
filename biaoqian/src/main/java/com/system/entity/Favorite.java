package com.system.entity;

import lombok.Data;
import java.util.Date;

@Data
public class Favorite {
    private Long id;
    private Long userId;
    private Long infoId;
    private Date createTime;
}

